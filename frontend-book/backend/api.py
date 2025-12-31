"""
RAG Chat API - FastAPI endpoint for chatbot
Handles user queries, retrieves context, generates responses
"""

import os
import logging
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import cohere
from qdrant_client import QdrantClient

# Load environment
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global clients (initialized on startup)
cohere_client: Optional[cohere.Client] = None
qdrant_client: Optional[QdrantClient] = None
config: Dict[str, Any] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize clients on startup, cleanup on shutdown."""
    global cohere_client, qdrant_client, config

    logger.info("Initializing RAG Chat API...")

    # Load configuration
    config = {
        "cohere_api_key": os.getenv("COHERE_API_KEY"),
        "qdrant_url": os.getenv("QDRANT_URL"),
        "qdrant_api_key": os.getenv("QDRANT_API_KEY"),
        "collection_name": os.getenv("COLLECTION_NAME", "docusaurus_content"),
        "embedding_model": "embed-english-v3.0",
        "chat_model": "command-r-08-2024",  # Updated to current available model
        "top_k": 5,
        "min_score": 0.5
    }

    # Validate required config
    if not config["cohere_api_key"]:
        raise ValueError("COHERE_API_KEY not found")
    if not config["qdrant_url"]:
        raise ValueError("QDRANT_URL not found")
    if not config["qdrant_api_key"]:
        raise ValueError("QDRANT_API_KEY not found")

    # Initialize clients
    cohere_client = cohere.Client(config["cohere_api_key"])
    qdrant_client = QdrantClient(url=config["qdrant_url"], api_key=config["qdrant_api_key"])

    logger.info("✓ API initialized successfully")

    yield

    # Cleanup (if needed)
    logger.info("Shutting down API...")


# Initialize FastAPI app
app = FastAPI(
    title="RAG Chat API",
    description="RAG-powered chatbot for ROS 2 documentation",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5000",
        "https://saba428.github.io"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]]
    conversation_id: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    collection_points: int
    version: str


# ============================================================================
# Core RAG Functions
# ============================================================================

def generate_query_embedding(query: str) -> List[float]:
    """Generate embedding for user query."""
    try:
        response = cohere_client.embed(
            texts=[query],
            model=config["embedding_model"],
            input_type="search_query"
        )
        return response.embeddings[0]
    except Exception as e:
        logger.error(f"Embedding generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Embedding generation failed: {str(e)}")


def search_qdrant(query_vector: List[float], top_k: int = 5, min_score: float = 0.5) -> List[Dict[str, Any]]:
    """Search Qdrant for relevant context."""
    try:
        results = qdrant_client.query_points(
            collection_name=config["collection_name"],
            query=query_vector,
            limit=top_k,
            score_threshold=min_score
        ).points

        # Format results
        contexts = []
        for result in results:
            contexts.append({
                "text": result.payload.get("content_preview", ""),
                "source_url": result.payload.get("source_url", ""),
                "score": result.score,
                "chunk_index": result.payload.get("chunk_index", 0)
            })

        return contexts

    except Exception as e:
        logger.error(f"Qdrant search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Vector search failed: {str(e)}")


def generate_response(query: str, contexts: List[Dict[str, Any]]) -> str:
    """Generate response using Cohere with retrieved context."""
    try:
        # Prepare context documents
        documents = [
            {
                "text": ctx["text"],
                "source": ctx["source_url"]
            }
            for ctx in contexts
        ]

        # System prompt for RAG
        preamble = """You are a helpful AI assistant specializing in ROS 2 (Robot Operating System 2), robotics, and AI integration.
You answer questions based on the provided documentation context.
Be accurate, concise, and helpful. If the context doesn't contain enough information to answer fully, say so and provide what you can."""

        # Generate response with RAG
        response = cohere_client.chat(
            message=query,
            model=config["chat_model"],
            documents=documents,
            preamble=preamble,
            temperature=0.3,
            max_tokens=500
        )

        return response.text

    except Exception as e:
        logger.error(f"Response generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Response generation failed: {str(e)}")


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "RAG Chat API is running",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        collection_info = qdrant_client.get_collection(config["collection_name"])
        return HealthResponse(
            status="healthy",
            collection_points=collection_info.points_count,
            version="1.0.0"
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - processes user query and returns RAG-powered response.

    Flow:
    1. Generate query embedding
    2. Search Qdrant for relevant context
    3. Generate response using Cohere with context
    4. Return response with sources
    """
    try:
        logger.info(f"Processing query: {request.message[:50]}...")

        # Step 1: Generate query embedding
        query_embedding = generate_query_embedding(request.message)
        logger.info("✓ Query embedding generated")

        # Step 2: Search for relevant context
        contexts = search_qdrant(
            query_embedding,
            top_k=config["top_k"],
            min_score=config["min_score"]
        )
        logger.info(f"✓ Found {len(contexts)} relevant contexts")

        if not contexts:
            return ChatResponse(
                response="I couldn't find relevant information in the documentation to answer your question. Could you please rephrase or ask about ROS 2, robotics, or AI-related topics?",
                sources=[],
                conversation_id=request.conversation_id
            )

        # Step 3: Generate response
        response_text = generate_response(request.message, contexts)
        logger.info("✓ Response generated")

        # Step 4: Prepare sources (deduplicate by URL)
        unique_sources = {}
        for ctx in contexts:
            url = ctx["source_url"]
            if url not in unique_sources:
                unique_sources[url] = {
                    "url": url,
                    "score": ctx["score"]
                }

        sources = list(unique_sources.values())

        return ChatResponse(
            response=response_text,
            sources=sources,
            conversation_id=request.conversation_id
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
