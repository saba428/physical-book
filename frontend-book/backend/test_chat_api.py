"""
Chat API Testing Script
Test the FastAPI chat endpoint directly
"""

import requests
import json
import time

API_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("=" * 60)
    print("1. TESTING HEALTH ENDPOINT")
    print("=" * 60)

    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        response.raise_for_status()
        data = response.json()

        print(f"[OK] Health check passed")
        print(f"   Status: {data['status']}")
        print(f"   Collection points: {data['collection_points']}")
        print(f"   Version: {data['version']}")
        return True
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to API. Is the server running?")
        print("       Run: python api.py")
        return False
    except Exception as e:
        print(f"[ERROR] Health check failed: {e}")
        return False


def test_chat_query(query: str):
    """Test a single chat query."""
    print(f"\n{'=' * 60}")
    print(f"Query: {query}")
    print("=" * 60)

    try:
        start_time = time.time()

        response = requests.post(
            f"{API_URL}/chat",
            json={"message": query},
            timeout=30
        )
        response.raise_for_status()

        elapsed = time.time() - start_time
        data = response.json()

        print(f"[OK] Response received in {elapsed:.2f}s")
        print(f"\nAssistant: {data['response']}")

        if data.get('sources'):
            print(f"\nSources ({len(data['sources'])}):")
            for i, source in enumerate(data['sources'], 1):
                print(f"  [{i}] {source['url']}")
                print(f"      Similarity: {source['score']:.4f}")

        return True

    except requests.exceptions.Timeout:
        print("[ERROR] Request timed out (>30s)")
        return False
    except requests.exceptions.HTTPError as e:
        print(f"[ERROR] HTTP error: {e}")
        if e.response is not None:
            print(f"        Response: {e.response.text}")
        return False
    except Exception as e:
        print(f"[ERROR] Query failed: {e}")
        return False


def run_tests():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("RAG CHAT API TEST SUITE")
    print("=" * 60)

    # Test 1: Health check
    if not test_health():
        print("\n[FAILED] Cannot proceed without healthy API")
        return

    # Test 2: Chat queries
    test_queries = [
        "What is ROS 2?",
        "How do I create a ROS 2 node?",
        "Explain URDF",
        "What is Gazebo?",
        "Tell me about Isaac Sim"
    ]

    print(f"\n{'=' * 60}")
    print("2. TESTING CHAT QUERIES")
    print("=" * 60)

    successful = 0
    total = len(test_queries)

    for query in test_queries:
        if test_chat_query(query):
            successful += 1
        time.sleep(1)  # Rate limiting

    # Final report
    print(f"\n{'=' * 60}")
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Total queries: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {total - successful}")
    print(f"Success rate: {successful/total*100:.1f}%")

    if successful == total:
        print("\n[SUCCESS] All tests passed! 🎉")
    else:
        print(f"\n[WARNING] {total - successful} tests failed")


if __name__ == "__main__":
    try:
        run_tests()
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] Tests cancelled by user")
    except Exception as e:
        print(f"\n[ERROR] Test suite failed: {e}")
