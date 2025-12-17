import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, Mock
from backend.src.main import app
from backend.src.services.rag_service import RAGService
from backend.src.services.gemini_service import GeminiService
from backend.src.services.qdrant_service import QdrantService
from backend.src.services.neon_service import NeonService


@pytest.fixture
def mock_rag_service():
    """Create a mock RAG service for testing"""
    mock_service = Mock(spec=RAGService)

    # Mock the generate_from_selected_text method
    mock_service.generate_from_selected_text = AsyncMock(
        return_value=("Answer based on selected text", 0.9)
    )

    # Mock the generate_from_retrieval method
    mock_service.generate_from_retrieval = AsyncMock(
        return_value=("Answer from retrieval", ["source1", "source2"], 0.8)
    )

    return mock_service


@pytest.fixture
def client(mock_rag_service):
    """Create a test client with mocked services"""
    # Temporarily replace the global rag_service instance
    from backend.src.api import query
    original_rag_service = query.rag_service
    query.rag_service = mock_rag_service

    with TestClient(app) as test_client:
        yield test_client

    # Restore original service
    query.rag_service = original_rag_service


def test_health_check(client):
    """Test the health check endpoint"""
    response = client.get("/health/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_query_endpoint_with_selected_text(client, mock_rag_service):
    """Test the query endpoint with selected text (AT2 scenario)"""
    # Arrange
    request_data = {
        "question": "What is a humanoid robot?",
        "selected_text": "A humanoid robot is a robot with physical characteristics that resemble the human body."
    }

    # Act
    response = client.post("/api/query", json=request_data)

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Answer based on selected text"
    assert data["sources"] == ["selected_text"]
    assert data["used_selected_text"] is True
    assert data["confidence_score"] == 0.9

    # Verify that the correct method was called on the service
    mock_rag_service.generate_from_selected_text.assert_called_once()


def test_query_endpoint_general_question(client, mock_rag_service):
    """Test the query endpoint with general question (AT1 scenario)"""
    # Arrange
    request_data = {
        "question": "What are the challenges of humanoid robots?",
        "selected_text": None
    }

    # Act
    response = client.post("/api/query", json=request_data)

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Answer from retrieval"
    assert data["sources"] == ["source1", "source2"]
    assert data["used_selected_text"] is False
    assert data["confidence_score"] == 0.8

    # Verify that the correct method was called on the service
    mock_rag_service.generate_from_retrieval.assert_called_once()


def test_query_endpoint_short_selected_text(client):
    """Test the query endpoint with short selected text"""
    # Arrange
    request_data = {
        "question": "What is this?",
        "selected_text": "Hi"  # Very short text
    }

    # Act
    response = client.post("/api/query", json=request_data)

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "too short" in data["answer"]
    assert data["used_selected_text"] is False


def test_query_endpoint_empty_question(client):
    """Test the query endpoint with empty question"""
    # Arrange
    request_data = {
        "question": "",
        "selected_text": None
    }

    # Act
    response = client.post("/api/query", json=request_data)

    # Assert
    assert response.status_code == 400


if __name__ == "__main__":
    pytest.main([__file__])