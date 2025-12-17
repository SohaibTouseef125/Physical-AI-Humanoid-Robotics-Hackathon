#!/usr/bin/env python3
"""
Test script to verify that all modules can be imported without errors.
This helps verify that our fixes for import issues are working correctly.
"""

def test_imports():
    """Test all the main imports that were causing issues"""
    print("Testing imports...")

    # Test the fixed rag_query model
    try:
        from src.models.rag_query import RAGQuery, RAGQueryResponse
        print("✅ Successfully imported RAGQuery and RAGQueryResponse")
    except ImportError as e:
        print(f"❌ Failed to import RAGQuery/RAGQueryResponse: {e}")
        return False

    # Test other models
    try:
        from src.models.user import User
        print("✅ Successfully imported User model")
    except ImportError as e:
        print(f"❌ Failed to import User: {e}")
        return False

    # Test the vectorizer (with the fixed embedding function)
    try:
        from src.processing.vectorizer import Vectorizer
        print("✅ Successfully imported Vectorizer")
    except ImportError as e:
        print(f"❌ Failed to import Vectorizer: {e}")
        return False

    # Test response formatter
    try:
        from src.rag.response_formatter import ResponseFormatter, RAGQueryResponse
        print("✅ Successfully imported ResponseFormatter")
    except ImportError as e:
        print(f"❌ Failed to import ResponseFormatter: {e}")
        return False

    # Test Gemini client
    try:
        from src.ai.gemini_client import GeminiClient
        print("✅ Successfully imported GeminiClient")
    except ImportError as e:
        print(f"❌ Failed to import GeminiClient: {e}")
        return False

    # Test RAG service
    try:
        from src.services.rag_service import RAGService
        print("✅ Successfully imported RAGService")
    except ImportError as e:
        print(f"❌ Failed to import RAGService: {e}")
        return False

    # Test the API modules
    try:
        from src.api.rag_endpoints import router as rag_router
        print("✅ Successfully imported RAG endpoints router")
    except ImportError as e:
        print(f"❌ Failed to import RAG endpoints: {e}")
        return False

    print("\n🎉 All imports successful! The backend code should run without import errors.")
    print("\nNote: The actual application may still require environment variables like")
    print("QDRANT_URL and QDRANT_API_KEY to run fully, but all code imports are fixed.")

    return True

if __name__ == "__main__":
    success = test_imports()
    if success:
        print("\n✅ Backend import tests PASSED")
    else:
        print("\n❌ Backend import tests FAILED")
        exit(1)