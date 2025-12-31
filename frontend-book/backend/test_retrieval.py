"""
RAG Retrieval Validation Script
Test vector search retrieval from Qdrant
"""

import os
from dotenv import load_dotenv
import cohere
from qdrant_client import QdrantClient

# Load environment variables
load_dotenv()

COHERE_API_KEY = os.getenv("COHERE_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "docusaurus_content")


def connect_qdrant():
    """Connect to Qdrant and display collection info."""
    print("=" * 60)
    print("RAG RETRIEVAL VALIDATION")
    print("=" * 60)
    print(f"\n1. Connecting to Qdrant: {QDRANT_URL}")

    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

    # Get collection info
    collection_info = client.get_collection(COLLECTION_NAME)
    print(f"[OK] Connected successfully!")
    print(f"   - Collection: {COLLECTION_NAME}")
    print(f"   - Total vectors: {collection_info.points_count}")
    print(f"   - Vector dimensions: {collection_info.config.params.vectors.size}")

    return client


def generate_query_embedding(query: str):
    """Generate embedding for search query."""
    print(f"\n2. Generating query embedding...")
    print(f"   Query: '{query}'")

    co = cohere.Client(COHERE_API_KEY)
    response = co.embed(
        texts=[query],
        model="embed-english-v3.0",
        input_type="search_query"  # Optimized for queries
    )

    print(f"[OK] Embedding generated (dimensions: {len(response.embeddings[0])})")
    return response.embeddings[0]


def search_qdrant(client, query_vector, top_k=5, min_score=0.5):
    """Search Qdrant for similar vectors."""
    print(f"\n3. Searching Qdrant (top-{top_k}, min similarity: {min_score})...")

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        score_threshold=min_score
    ).points

    print(f"[OK] Found {len(results)} relevant chunks")
    return results


def display_results(results):
    """Display search results."""
    print("\n4. Retrieved Content:")
    print("-" * 60)

    for i, result in enumerate(results, 1):
        # Clean preview text to avoid unicode issues
        preview = result.payload['content_preview'][:150]
        preview = preview.encode('ascii', 'ignore').decode('ascii')

        print(f"\n[{i}] Similarity Score: {result.score:.4f}")
        print(f"    Source: {result.payload['source_url']}")
        print(f"    Chunk Index: {result.payload['chunk_index']}")
        print(f"    Preview: {preview}...")
        print(f"    Tokens: {result.payload['token_count']}")


def run_validation():
    """Run complete validation with multiple test queries."""
    # Test queries
    test_queries = [
        "What is ROS 2?",
        "How do I create a ROS 2 node?",
        "What is URDF?",
        "Explain Gazebo simulation",
        "What is Isaac Sim?"
    ]

    try:
        # Connect to Qdrant
        client = connect_qdrant()

        successful_queries = 0
        total_similarity = 0.0

        # Run each test query
        for idx, query in enumerate(test_queries, 1):
            print(f"\n{'='*60}")
            print(f"TEST QUERY {idx}/{len(test_queries)}")
            print(f"{'='*60}")

            # Generate embedding
            query_embedding = generate_query_embedding(query)

            # Search Qdrant
            results = search_qdrant(client, query_embedding, top_k=5, min_score=0.5)

            # Display results
            if results:
                display_results(results)
                successful_queries += 1
                # Calculate average similarity
                avg_sim = sum(r.score for r in results) / len(results)
                total_similarity += avg_sim
                print(f"\n[OK] Query successful (avg similarity: {avg_sim:.4f})")
            else:
                print("\n[FAIL] No relevant results found")

        # Final Report
        print(f"\n{'='*60}")
        print("VALIDATION REPORT")
        print(f"{'='*60}")
        print(f"Total queries: {len(test_queries)}")
        print(f"Successful queries: {successful_queries}")
        print(f"Success rate: {successful_queries/len(test_queries)*100:.1f}%")

        if successful_queries > 0:
            print(f"Average similarity: {total_similarity/successful_queries:.4f}")

        if successful_queries == len(test_queries):
            print("\n[SUCCESS] VALIDATION PASSED - RAG retrieval pipeline is functional!")
        else:
            print(f"\n[WARNING] VALIDATION PARTIAL - {len(test_queries)-successful_queries} queries failed")

    except Exception as e:
        print(f"\n[ERROR] VALIDATION FAILED: {e}")
        raise


if __name__ == "__main__":
    run_validation()
