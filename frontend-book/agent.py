#!/usr/bin/env python3
"""
Query Validation Tool for RAG Retrieval System
Validate vector search quality by running semantic queries against Qdrant

Usage:
    python agent.py "What is ROS 2?"
    python agent.py "URDF tutorial" --top-k 10 --min-score 0.7
    python agent.py --queries-file test_queries.txt
"""

import os
import sys
import argparse
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
import cohere
from qdrant_client import QdrantClient
from dotenv import load_dotenv


# ============================================================================
# Data Models
# ============================================================================

@dataclass
class Config:
    """Runtime configuration for query validation tool"""
    cohere_api_key: str
    qdrant_url: str
    qdrant_api_key: str
    collection_name: str = "docusaurus_content"
    embedding_model: str = "embed-english-v3.0"
    top_k: int = 5
    min_score: float = 0.5

    @classmethod
    def from_env(cls, top_k: Optional[int] = None, min_score: Optional[float] = None) -> 'Config':
        """
        Load configuration from environment variables.

        Args:
            top_k: Override default top-k from CLI
            min_score: Override default min-score from CLI

        Returns:
            Config instance with loaded values

        Raises:
            ValueError: If required environment variables missing
        """
        load_dotenv()

        config = cls(
            cohere_api_key=os.getenv("COHERE_API_KEY", ""),
            qdrant_url=os.getenv("QDRANT_URL", ""),
            qdrant_api_key=os.getenv("QDRANT_API_KEY", ""),
            collection_name=os.getenv("COLLECTION_NAME", "docusaurus_content"),
        )

        # Apply CLI overrides
        if top_k is not None:
            config.top_k = top_k
        if min_score is not None:
            config.min_score = min_score

        return config

    def validate(self) -> None:
        """
        Validate configuration values.

        Raises:
            ValueError: If any required field is missing or invalid
        """
        if not self.cohere_api_key:
            raise ValueError(
                "COHERE_API_KEY not found in environment. "
                "Please add it to your .env file."
            )
        if not self.qdrant_url:
            raise ValueError(
                "QDRANT_URL not found in environment. "
                "Please add it to your .env file."
            )
        if not self.qdrant_api_key:
            raise ValueError(
                "QDRANT_API_KEY not found in environment. "
                "Please add it to your .env file."
            )
        if self.top_k <= 0:
            raise ValueError(f"top_k must be positive, got {self.top_k}")
        if not (0.0 <= self.min_score <= 1.0):
            raise ValueError(f"min_score must be between 0 and 1, got {self.min_score}")


@dataclass
class Query:
    """User-provided search query"""
    text: str
    embedding: Optional[List[float]] = None

    def validate(self) -> bool:
        """Check if query is valid (non-empty)"""
        return bool(self.text and self.text.strip())

    def sanitize(self) -> 'Query':
        """Clean query text (strip whitespace, limit length)"""
        sanitized_text = self.text.strip()[:1000]  # Max 1000 chars
        return Query(text=sanitized_text, embedding=self.embedding)


@dataclass
class SearchResult:
    """Single retrieved document chunk with metadata"""
    chunk_text: str
    source_url: str
    similarity_score: float
    chunk_index: int
    metadata: Dict[str, Any]

    def preview(self, length: int = 150) -> str:
        """Get truncated preview of chunk text"""
        if len(self.chunk_text) <= length:
            return self.chunk_text
        return self.chunk_text[:length] + "..."

    def display_score(self) -> str:
        """Format similarity score for display (4 decimal places)"""
        return f"{self.similarity_score:.4f}"


# ============================================================================
# Client Initialization
# ============================================================================

def init_cohere(api_key: str) -> cohere.Client:
    """
    Initialize Cohere API client.

    Args:
        api_key: Cohere API authentication key

    Returns:
        Configured Cohere client
    """
    return cohere.Client(api_key)


def init_qdrant(url: str, api_key: str) -> QdrantClient:
    """
    Initialize Qdrant database client.

    Args:
        url: Qdrant cluster URL
        api_key: Qdrant API authentication key

    Returns:
        Configured Qdrant client
    """
    return QdrantClient(url=url, api_key=api_key)


# ============================================================================
# Core Functions
# ============================================================================

def generate_embedding(client: cohere.Client, query: str, model: str) -> List[float]:
    """
    Generate embedding vector for query text.

    Args:
        client: Cohere API client
        query: Query text to embed
        model: Embedding model identifier

    Returns:
        1024-dimensional embedding vector

    Raises:
        Exception: If API call fails
    """
    try:
        response = client.embed(
            texts=[query],
            model=model,
            input_type="search_query"  # Optimized for queries (vs search_document for indexing)
        )
        return response.embeddings[0]
    except Exception as e:
        print(f"Error generating embedding: {e}", file=sys.stderr)
        print("Troubleshooting:", file=sys.stderr)
        print("  - Check your COHERE_API_KEY is valid", file=sys.stderr)
        print("  - Verify you have API quota remaining", file=sys.stderr)
        print("  - Try again in a moment if rate limited", file=sys.stderr)
        raise


def search_qdrant(
    client: QdrantClient,
    query_vector: List[float],
    collection: str,
    top_k: int,
    min_score: float
) -> List[SearchResult]:
    """
    Search vector store for similar chunks.

    Args:
        client: Qdrant database client
        query_vector: Query embedding vector
        collection: Collection name to search
        top_k: Maximum number of results
        min_score: Minimum similarity threshold

    Returns:
        List of SearchResult objects, ranked by score (descending)
    """
    try:
        results = client.query_points(
            collection_name=collection,
            query=query_vector,
            limit=top_k,
            score_threshold=min_score
        ).points

        # Convert Qdrant points to SearchResult objects
        search_results = []
        for point in results:
            result = SearchResult(
                chunk_text=point.payload.get("content_preview", ""),
                source_url=point.payload.get("source_url", ""),
                similarity_score=point.score,
                chunk_index=point.payload.get("chunk_index", 0),
                metadata={
                    "token_count": point.payload.get("token_count", 0),
                    "content_hash": point.payload.get("content_hash", "")
                }
            )
            search_results.append(result)

        return search_results

    except Exception as e:
        print(f"Error searching Qdrant: {e}", file=sys.stderr)
        print("Troubleshooting:", file=sys.stderr)
        print(f"  - Check Qdrant is accessible at {client._client.rest_uri}", file=sys.stderr)
        print("  - Verify your QDRANT_API_KEY is valid", file=sys.stderr)
        print(f"  - Ensure collection '{collection}' exists", file=sys.stderr)
        raise


def display_results(query: str, results: List[SearchResult]) -> None:
    """
    Print formatted results to stdout.

    Args:
        query: Original query string
        results: List of search results to display
    """
    print("=" * 60)
    print(f'QUERY: "{query}"')
    print("=" * 60)
    print()

    if not results:
        print("No relevant results found.")
        print()
        print("Suggestions:")
        print("  - Try lowering the --min-score threshold")
        print("  - Rephrase your query")
        print("  - Check if the topic is covered in the documentation")
        print("=" * 60)
        return

    print(f"Results ({len(results)} found):")
    print("-" * 60)
    print()

    for i, result in enumerate(results, 1):
        print(f"[{i}] Score: {result.display_score()}")
        print(f"    Source: {result.source_url}")
        print(f"    Chunk: {result.chunk_index}")
        print(f"    Preview: {result.preview(150)}")
        print()

    print("=" * 60)


# ============================================================================
# Query Processing
# ============================================================================

def process_single_query(query_text: str, config: Config) -> int:
    """
    Process a single query end-to-end.

    Args:
        query_text: Query string from user
        config: Runtime configuration

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Validate and sanitize query
        query = Query(text=query_text)
        if not query.validate():
            print("Error: Query cannot be empty", file=sys.stderr)
            return 1
        query = query.sanitize()

        # Initialize clients
        print("Initializing clients...", end=" ", flush=True)
        cohere_client = init_cohere(config.cohere_api_key)
        qdrant_client = init_qdrant(config.qdrant_url, config.qdrant_api_key)
        print("[OK]")

        # Generate embedding
        print("Generating embedding...", end=" ", flush=True)
        query.embedding = generate_embedding(cohere_client, query.text, config.embedding_model)
        print("[OK]")

        # Search Qdrant
        print("Searching Qdrant...", end=" ", flush=True)
        results = search_qdrant(
            qdrant_client,
            query.embedding,
            config.collection_name,
            config.top_k,
            config.min_score
        )
        print("[OK]")
        print()

        # Display results
        display_results(query.text, results)

        return 0

    except KeyboardInterrupt:
        print("\n\nInterrupted by user", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\n\nError processing query: {e}", file=sys.stderr)
        return 1


def process_batch_queries(file_path: str, config: Config) -> int:
    """
    Process multiple queries from a file.

    Args:
        file_path: Path to file with queries (one per line)
        config: Runtime configuration

    Returns:
        Exit code (0 if all successful, 1 if any failed)
    """
    try:
        # Read queries from file
        with open(file_path, 'r', encoding='utf-8') as f:
            queries = [line.strip() for line in f if line.strip()]

        if not queries:
            print(f"Error: No queries found in {file_path}", file=sys.stderr)
            return 1

        print(f"Processing {len(queries)} queries from {file_path}")
        print("=" * 60)
        print()

        successful = 0
        failed = 0

        for i, query_text in enumerate(queries, 1):
            print(f"\n{'='*60}")
            print(f"BATCH QUERY {i}/{len(queries)}")
            print(f"{'='*60}\n")

            exit_code = process_single_query(query_text, config)
            if exit_code == 0:
                successful += 1
            else:
                failed += 1
                print(f"Warning: Query {i} failed, continuing...", file=sys.stderr)

        # Summary
        print("\n" + "=" * 60)
        print("BATCH SUMMARY")
        print("=" * 60)
        print(f"Total queries: {len(queries)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Success rate: {successful/len(queries)*100:.1f}%")
        print("=" * 60)

        return 0 if failed == 0 else 1

    except FileNotFoundError:
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error processing batch: {e}", file=sys.stderr)
        return 1


# ============================================================================
# CLI Entry Point
# ============================================================================

def validate_inputs(args: argparse.Namespace) -> None:
    """
    Validate CLI argument combinations and values.

    Args:
        args: Parsed command-line arguments

    Raises:
        ValueError: If invalid arguments
    """
    if args.top_k is not None and args.top_k <= 0:
        raise ValueError("top_k must be a positive integer")

    if args.min_score is not None and not (0.0 <= args.min_score <= 1.0):
        raise ValueError("min_score must be between 0 and 1")


def main() -> int:
    """Main entry point with CLI argument parsing"""
    parser = argparse.ArgumentParser(
        description="Query validation tool for RAG retrieval system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python agent.py "What is ROS 2?"
  python agent.py "URDF tutorial" --top-k 10 --min-score 0.7
  python agent.py --queries-file test_queries.txt

Configuration:
  Set these environment variables in backend/.env:
    COHERE_API_KEY, QDRANT_URL, QDRANT_API_KEY, COLLECTION_NAME
        """
    )

    # Mutually exclusive: single query OR batch file
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "query",
        nargs="?",
        help="Search query text"
    )
    group.add_argument(
        "--queries-file",
        metavar="FILE",
        help="File with queries (one per line)"
    )

    # Optional parameters
    parser.add_argument(
        "--top-k",
        type=int,
        metavar="N",
        help="Number of results to return (default: 5)"
    )
    parser.add_argument(
        "--min-score",
        type=float,
        metavar="S",
        help="Minimum similarity threshold 0-1 (default: 0.5)"
    )

    args = parser.parse_args()

    try:
        # Validate inputs
        validate_inputs(args)

        # Load and validate configuration
        config = Config.from_env(top_k=args.top_k, min_score=args.min_score)
        config.validate()

        # Process query or batch
        if args.query:
            return process_single_query(args.query, config)
        else:
            return process_batch_queries(args.queries_file, config)

    except ValueError as e:
        print(f"Configuration Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
