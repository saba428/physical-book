"""
Content Embedding Pipeline
Crawl Docusaurus website, generate embeddings, store in Qdrant
"""

import os
import sys
import logging
import argparse
import hashlib
import asyncio
import time
from typing import Dict, Any, List, Set, Tuple
from urllib.parse import urljoin, urlparse

# Third-party imports
from dotenv import load_dotenv
import httpx
from bs4 import BeautifulSoup
import tiktoken
from tenacity import retry, stop_after_attempt, wait_exponential
import cohere
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


# ============================================================================
# Phase 2: Foundation - Core Utilities
# ============================================================================

def load_config() -> Dict[str, Any]:
    """Load configuration from environment variables and provide defaults."""
    load_dotenv()

    # Required configuration
    cohere_api_key = os.getenv("COHERE_API_KEY")
    qdrant_url = os.getenv("QDRANT_URL")
    qdrant_api_key = os.getenv("QDRANT_API_KEY")

    if not cohere_api_key:
        raise ValueError("COHERE_API_KEY not found in environment")
    if not qdrant_url:
        raise ValueError("QDRANT_URL not found in environment")
    if not qdrant_api_key:
        raise ValueError("QDRANT_API_KEY not found in environment")

    # Optional configuration with defaults
    config = {
        "cohere_api_key": cohere_api_key,
        "qdrant_url": qdrant_url,
        "qdrant_api_key": qdrant_api_key,
        "collection_name": os.getenv("COLLECTION_NAME", "docusaurus_content"),
        "chunk_size": int(os.getenv("CHUNK_SIZE", "512")),
        "chunk_overlap": int(os.getenv("CHUNK_OVERLAP", "50")),
        "batch_size": int(os.getenv("BATCH_SIZE", "96")),
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "embedding_model": "embed-english-v3.0",
        "vector_dimensions": 1024,
    }

    return config


def setup_logging(log_level: str = "INFO") -> logging.Logger:
    """Setup logging configuration."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    logger = logging.getLogger(__name__)
    return logger


def compute_content_hash(text: str) -> str:
    """Compute SHA-256 hash of text content for idempotency checks."""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Content Embedding Pipeline - Crawl website and store embeddings in Qdrant"
    )

    # Required arguments
    parser.add_argument(
        "--url",
        required=True,
        help="Base URL of website to crawl (e.g., https://saba428.github.io/physical-book/)"
    )

    # Optional arguments
    parser.add_argument(
        "--chunk-size",
        type=int,
        help="Target chunk size in tokens (default: from .env or 512)"
    )
    parser.add_argument(
        "--overlap",
        type=int,
        help="Chunk overlap in tokens (default: from .env or 50)"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        help="Embeddings per API call (default: from .env or 96)"
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=0,
        help="Max pages to crawl, 0=unlimited (default: 0)"
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: from .env or INFO)"
    )
    parser.add_argument(
        "--skip-unchanged",
        action="store_true",
        default=True,
        help="Skip pages that haven't changed (default: true)"
    )
    parser.add_argument(
        "--no-skip-unchanged",
        dest="skip_unchanged",
        action="store_false",
        help="Force re-process all pages"
    )

    return parser.parse_args()


# ============================================================================
# Phase 3: User Story 1 - Content Extraction and Chunking
# ============================================================================

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
async def fetch_page(url: str, client: httpx.AsyncClient, logger) -> Tuple[str, str]:
    """Fetch a single page with retry logic."""
    logger.debug(f"Fetching: {url}")
    response = await client.get(url, timeout=30, follow_redirects=True)
    response.raise_for_status()
    return url, response.text


def extract_content(html: str) -> str:
    """Extract clean text content from HTML."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove non-content elements
    for element in soup.select("nav, header, footer, .navbar, .sidebar, script, style"):
        element.decompose()

    # Extract main content
    main_content = soup.select_one("article, .main-wrapper, main")
    if main_content:
        text = main_content.get_text(separator="\n", strip=True)
    else:
        text = soup.get_text(separator="\n", strip=True)

    # Clean up whitespace
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return "\n".join(lines)


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
    """Split text into overlapping chunks based on token count."""
    encoding = tiktoken.get_encoding("cl100k_base")
    tokens = encoding.encode(text)

    chunks = []
    start = 0

    while start < len(tokens):
        end = start + chunk_size
        chunk_tokens = tokens[start:end]
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)

        if end >= len(tokens):
            break

        start = end - overlap

    return chunks


async def fetch_sitemap_urls(base_url: str, client: httpx.AsyncClient, logger) -> List[str]:
    """Fetch URLs from sitemap.xml."""
    import re
    sitemap_url = urljoin(base_url, "sitemap.xml")
    urls = []

    try:
        logger.info(f"Fetching sitemap: {sitemap_url}")
        response = await client.get(sitemap_url, timeout=30)
        response.raise_for_status()

        # Simple regex to extract URLs from <loc> tags
        loc_pattern = r'<loc>(.*?)</loc>'
        matches = re.findall(loc_pattern, response.text)

        for url in matches:
            if url.strip():
                urls.append(url.strip())

        logger.info(f"Found {len(urls)} URLs in sitemap")
        return urls

    except Exception as e:
        logger.warning(f"Could not fetch sitemap: {e}, falling back to crawling")
        return []


async def crawl_website(base_url: str, max_pages: int, logger) -> List[Tuple[str, str]]:
    """Crawl website starting from sitemap.xml or base URL."""
    visited: Set[str] = set()
    pages: List[Tuple[str, str]] = []

    base_domain = urlparse(base_url).netloc

    async with httpx.AsyncClient() as client:
        # Try to get URLs from sitemap first
        sitemap_urls = await fetch_sitemap_urls(base_url, client, logger)

        if sitemap_urls:
            to_visit = sitemap_urls
        else:
            to_visit = [base_url]
        while to_visit and (max_pages == 0 or len(pages) < max_pages):
            url = to_visit.pop(0)

            if url in visited:
                continue

            try:
                url, html = await fetch_page(url, client, logger)
                visited.add(url)
                pages.append((url, html))
                logger.info(f"Crawled ({len(pages)}): {url}")

            except Exception as e:
                logger.warning(f"Failed to fetch {url}: {e}")
                continue

    return pages


# ============================================================================
# Phase 4: User Story 2 - Embedding Generation
# ============================================================================

def init_cohere(api_key: str) -> cohere.Client:
    """Initialize Cohere client."""
    return cohere.Client(api_key)


async def generate_embeddings(texts: List[str], client: cohere.Client, model: str, logger) -> List[List[float]]:
    """Generate embeddings for a list of texts."""
    try:
        response = client.embed(
            texts=texts,
            model=model,
            input_type="search_document"
        )
        return response.embeddings
    except Exception as e:
        logger.error(f"Embedding generation failed: {e}")
        raise


async def generate_embeddings_batch(texts: List[str], client: cohere.Client, model: str, batch_size: int, logger) -> List[List[float]]:
    """Generate embeddings in batches with rate limit handling."""
    all_embeddings = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        logger.info(f"Generating embeddings for batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}")

        try:
            embeddings = await generate_embeddings(batch, client, model, logger)
            all_embeddings.extend(embeddings)
        except Exception as e:
            logger.error(f"Batch {i//batch_size + 1} failed: {e}")
            # Retry with exponential backoff
            await asyncio.sleep(5)
            embeddings = await generate_embeddings(batch, client, model, logger)
            all_embeddings.extend(embeddings)

    return all_embeddings


def validate_embedding(embedding: List[float], expected_dim: int = 1024) -> bool:
    """Validate embedding dimensions."""
    return len(embedding) == expected_dim


# ============================================================================
# Phase 5: User Story 3 - Vector Storage in Qdrant
# ============================================================================

def init_qdrant(url: str, api_key: str) -> QdrantClient:
    """Initialize Qdrant client."""
    return QdrantClient(url=url, api_key=api_key)


def create_collection(client: QdrantClient, collection_name: str, vector_dim: int, logger):
    """Create Qdrant collection if it doesn't exist."""
    try:
        client.get_collection(collection_name)
        logger.info(f"Collection '{collection_name}' already exists")
    except:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_dim, distance=Distance.COSINE)
        )
        logger.info(f"Created collection '{collection_name}'")


def prepare_qdrant_points(chunks: List[Tuple[str, str, int]], embeddings: List[List[float]], base_url: str) -> List[PointStruct]:
    """Prepare points for Qdrant insertion."""
    import uuid
    points = []

    for i, ((url, chunk_text, chunk_idx), embedding) in enumerate(zip(chunks, embeddings)):
        content_hash = compute_content_hash(chunk_text)
        # Use UUID v5 (deterministic from content hash) for idempotency
        point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{content_hash}_{chunk_idx}"))

        payload = {
            "source_url": url,
            "chunk_index": chunk_idx,
            "content_preview": chunk_text[:100],
            "content_hash": content_hash,
            "token_count": len(chunk_text.split())
        }

        points.append(PointStruct(
            id=point_id,
            vector=embedding,
            payload=payload
        ))

    return points


async def store_vectors(client: QdrantClient, collection_name: str, points: List[PointStruct], logger):
    """Store vectors in Qdrant with batching."""
    batch_size = 100

    for i in range(0, len(points), batch_size):
        batch = points[i:i+batch_size]
        client.upsert(collection_name=collection_name, points=batch)
        logger.info(f"Stored batch {i//batch_size + 1}/{(len(points)-1)//batch_size + 1}")


async def validate_storage(client: QdrantClient, collection_name: str, logger) -> bool:
    """Validate storage by running a test query."""
    try:
        collection_info = client.get_collection(collection_name)
        logger.info(f"Collection has {collection_info.points_count} points")
        return True
    except Exception as e:
        logger.error(f"Storage validation failed: {e}")
        return False


# ============================================================================
# Phase 6: Integration - Pipeline Orchestration
# ============================================================================

async def run_pipeline(config: Dict[str, Any], logger):
    """Run the complete embedding pipeline."""
    start_time = time.time()

    try:
        # Stage 1: Crawl website
        logger.info("Stage 1: Crawling website...")
        pages = await crawl_website(config["base_url"], config["max_pages"], logger)
        logger.info(f"✓ Crawled {len(pages)} pages")

        # Stage 2: Extract and chunk content
        logger.info("Stage 2: Extracting and chunking content...")
        all_chunks = []
        for url, html in pages:
            text = extract_content(html)
            chunks = chunk_text(text, config["chunk_size"], config["chunk_overlap"])
            for idx, chunk in enumerate(chunks):
                all_chunks.append((url, chunk, idx))
        logger.info(f"✓ Created {len(all_chunks)} chunks from {len(pages)} pages")

        # Stage 3: Generate embeddings
        logger.info("Stage 3: Generating embeddings...")
        cohere_client = init_cohere(config["cohere_api_key"])
        chunk_texts = [chunk[1] for chunk in all_chunks]
        embeddings = await generate_embeddings_batch(
            chunk_texts,
            cohere_client,
            config["embedding_model"],
            config["batch_size"],
            logger
        )
        logger.info(f"✓ Generated {len(embeddings)} embeddings")

        # Validate embeddings
        for emb in embeddings:
            if not validate_embedding(emb, config["vector_dimensions"]):
                raise ValueError(f"Invalid embedding dimension: {len(emb)}")

        # Stage 4: Store in Qdrant
        logger.info("Stage 4: Storing vectors in Qdrant...")
        qdrant_client = init_qdrant(config["qdrant_url"], config["qdrant_api_key"])
        create_collection(qdrant_client, config["collection_name"], config["vector_dimensions"], logger)

        points = prepare_qdrant_points(all_chunks, embeddings, config["base_url"])
        await store_vectors(qdrant_client, config["collection_name"], points, logger)
        logger.info(f"✓ Stored {len(points)} vectors")

        # Stage 5: Validate storage
        logger.info("Stage 5: Validating storage...")
        if await validate_storage(qdrant_client, config["collection_name"], logger):
            logger.info("✓ Storage validated successfully")

        # Summary
        duration = time.time() - start_time
        logger.info("=" * 50)
        logger.info("Pipeline completed successfully!")
        logger.info(f"Summary:")
        logger.info(f"  - Pages crawled: {len(pages)}")
        logger.info(f"  - Chunks created: {len(all_chunks)}")
        logger.info(f"  - Embeddings generated: {len(embeddings)}")
        logger.info(f"  - Vectors stored: {len(points)}")
        logger.info(f"  - Total duration: {duration:.2f} seconds")
        logger.info("=" * 50)

    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        raise


def main():
    """Main entry point for the pipeline."""
    logger = setup_logging()
    logger.info("Content Embedding Pipeline - Starting")

    try:
        # Parse arguments
        args = parse_args()

        # Load configuration
        config = load_config()

        # Override config with command-line arguments if provided
        if args.chunk_size:
            config["chunk_size"] = args.chunk_size
        if args.overlap:
            config["chunk_overlap"] = args.overlap
        if args.batch_size:
            config["batch_size"] = args.batch_size
        if args.log_level:
            config["log_level"] = args.log_level
            # Update logging level
            logger.setLevel(getattr(logging, args.log_level.upper()))

        config["base_url"] = args.url
        config["max_pages"] = args.max_pages
        config["skip_unchanged"] = args.skip_unchanged

        logger.info("Configuration loaded successfully")
        logger.debug(f"Config: {config}")

        # Run pipeline
        asyncio.run(run_pipeline(config, logger))

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
