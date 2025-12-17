import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from backend.src.services.rag_service import RAGService


@pytest.fixture
def mock_services():
    """Mock the required services for RAGService"""
    gemini_service = Mock()
    qdrant_service = Mock()
    neon_service = Mock()

    return {
        'gemini_service': gemini_service,
        'qdrant_service': qdrant_service,
        'neon_service': neon_service
    }


@pytest.fixture
def rag_service(mock_services):
    """Create a RAGService instance with mocked dependencies"""
    return RAGService(
        gemini_service=mock_services['gemini_service'],
        qdrant_service=mock_services['qdrant_service'],
        neon_service=mock_services['neon_service']
    )


@pytest.mark.asyncio
async def test_generate_from_selected_text(rag_service, mock_services):
    """Test generating answer from selected text (AT2 scenario)"""
    # Arrange
    question = "What is a humanoid robot?"
    selected_text = "A humanoid robot is a robot with physical characteristics that resemble the human body."

    expected_answer = "A humanoid robot is a robot designed to look like humans."
    expected_confidence = 0.8

    mock_services['gemini_service'].generate_answer = AsyncMock(
        return_value=(expected_answer, expected_confidence)
    )

    # Act
    answer, confidence = await rag_service.generate_from_selected_text(question, selected_text)

    # Assert
    assert answer == expected_answer
    assert confidence == expected_confidence

    # Verify that generate_answer was called with the correct prompt
    mock_services['gemini_service'].generate_answer.assert_called_once()
    call_args = mock_services['gemini_service'].generate_answer.call_args[0][0]
    assert "ONLY USE THE FOLLOWING TEXT AS YOUR SOURCE OF INFORMATION" in call_args
    assert selected_text in call_args
    assert question in call_args


@pytest.mark.asyncio
async def test_generate_from_retrieval(rag_service, mock_services):
    """Test generating answer from retrieval (AT1 scenario)"""
    # Arrange
    question = "What are the challenges of humanoid robots?"

    mock_embedding = [0.1, 0.2, 0.3]
    mock_services['gemini_service'].generate_embeddings = AsyncMock(return_value=mock_embedding)

    search_results = [
        {
            'payload': {'text_snippet': 'One challenge is maintaining balance while walking.', 'doc_id': 'doc1'},
            'score': 0.9
        },
        {
            'payload': {'text_snippet': 'Another challenge is dexterous manipulation.', 'doc_id': 'doc2'},
            'score': 0.8
        }
    ]
    mock_services['qdrant_service'].search_similar = AsyncMock(return_value=search_results)

    expected_answer = "Humanoid robots face challenges in balance and manipulation."
    expected_confidence = 0.7
    expected_sources = ['doc1', 'doc2']

    mock_services['gemini_service'].generate_answer = AsyncMock(
        return_value=(expected_answer, expected_confidence)
    )

    # Act
    answer, sources, confidence = await rag_service.generate_from_retrieval(question)

    # Assert
    assert answer == expected_answer
    assert set(sources) == set(expected_sources)
    assert confidence == expected_confidence

    # Verify that the correct services were called
    mock_services['gemini_service'].generate_embeddings.assert_called_once_with(question)
    mock_services['qdrant_service'].search_similar.assert_called_once_with(
        query_embedding=mock_embedding,
        limit=5
    )


@pytest.mark.asyncio
async def test_generate_from_retrieval_no_results(rag_service, mock_services):
    """Test retrieval when no relevant documents are found"""
    # Arrange
    question = "What color is the sky?"

    mock_embedding = [0.1, 0.2, 0.3]
    mock_services['gemini_service'].generate_embeddings = AsyncMock(return_value=mock_embedding)

    mock_services['qdrant_service'].search_similar = AsyncMock(return_value=[])

    # Act
    answer, sources, confidence = await rag_service.generate_from_retrieval(question)

    # Assert
    assert "couldn't find any relevant information" in answer.lower()
    assert sources == []
    assert confidence == 0.5


if __name__ == "__main__":
    pytest.main([__file__])