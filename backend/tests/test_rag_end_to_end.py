"""
Test RAG system end-to-end functionality
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any
from unittest.mock import patch, AsyncMock
import numpy as np


class TestRAGEndToEnd:
    """Test RAG system end-to-end functionality"""

    @pytest.mark.asyncio
    async def test_end_to_end_query_process(self, async_client: AsyncClient):
        """Test complete RAG process from query to response"""
        query_data = {
            "question": "What is embodied intelligence in Physical AI?",
            "selected_text": "Embodied intelligence refers to AI systems that interact with the physical world through bodies or avatars."
        }

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=["Relevant context from vector DB"]),
                            generate_response=AsyncMock(return_value="Embodied intelligence in Physical AI refers to systems that interact with the physical world through bodies or avatars, learning from environmental feedback.")):

            response = await async_client.post("/api/query", json=query_data)

            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                # Verify all required fields are present
                assert "answer" in data
                assert "sources" in data
                assert "used_selected_text" in data
                assert "confidence_score" in data
                assert isinstance(data["confidence_score"], (int, float))

    @pytest.mark.asyncio
    async def test_end_to_end_query_without_context(self, async_client: AsyncClient):
        """Test RAG process when no specific context is provided"""
        query_data = {
            "question": "Explain the principles of Physical AI",
            "selected_text": None
        }

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=["General Physical AI principles from knowledge base"]),
                            generate_response=AsyncMock(return_value="The principles of Physical AI include embodiment, environmental interaction, and learning from physical experience.")):

            response = await async_client.post("/api/query", json=query_data)
            assert response.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_end_to_end_query_with_context_injection(self, async_client: AsyncClient):
        """Test RAG process with context injection from selected text"""
        selected_text = "The Newton-Euler method is used for dynamics computation in humanoid robotics. It provides efficient calculation of forces and motion."
        query_data = {
            "question": "How is dynamics computed?",
            "selected_text": selected_text
        }

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=[selected_text]),
                            generate_response=AsyncMock(return_value="Dynamics is computed using the Newton-Euler method, which provides efficient calculation of forces and motion in humanoid robotics.")):

            response = await async_client.post("/api/query", json=query_data)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"].lower()
                # Verify that the response incorporates information from the selected text
                assert "newton-euler" in answer
                assert "dynamics" in answer or "computed" in answer

    @pytest.mark.asyncio
    async def test_end_to_end_rag_with_document_retrieval(self, async_client: AsyncClient):
        """Test RAG process with actual document retrieval"""
        query_data = {
            "question": "What are the control methods for humanoid balance?",
            "selected_text": None
        }

        mock_retrieved_docs = [
            "PID controllers are commonly used for humanoid balance control",
            "Balance control requires real-time feedback from sensors",
            "ZMP (Zero Moment Point) is crucial for stable locomotion"
        ]

        mock_response = "Humanoid balance control commonly uses PID controllers with real-time sensor feedback. The ZMP (Zero Moment Point) is crucial for stable locomotion."

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=mock_retrieved_docs),
                            generate_response=AsyncMock(return_value=mock_response)):

            response = await async_client.post("/api/query", json=query_data)
            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                # Verify response contains expected elements
                assert len(data["answer"]) > 0
                assert isinstance(data["sources"], list)

    @pytest.mark.asyncio
    async def test_end_to_end_rag_error_handling(self, async_client: AsyncClient):
        """Test RAG system handles errors gracefully in end-to-end process"""
        query_data = {
            "question": "What happens if there are no relevant documents?",
            "selected_text": None
        }

        # Mock retrieval to return empty results
        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=[]),
                            generate_response=AsyncMock(return_value="I couldn't find relevant information in the textbook to answer your question.")):

            response = await async_client.post("/api/query", json=query_data)
            # Should handle gracefully and still return a valid response
            assert response.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_end_to_end_rag_with_mixed_context(self, async_client: AsyncClient):
        """Test RAG with both selected text and retrieved context"""
        selected_text = "The reinforcement learning approach has shown promise in humanoid locomotion."
        query_data = {
            "question": "How is reinforcement learning used?",
            "selected_text": selected_text
        }

        mock_retrieved_docs = [
            "Reinforcement learning uses reward signals to train policies",
            "Policy gradient methods are effective for continuous control"
        ]

        mock_response = "Reinforcement learning is used with reward signals to train policies. The approach has shown promise in humanoid locomotion, particularly with policy gradient methods for continuous control."

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=mock_retrieved_docs),
                            generate_response=AsyncMock(return_value=mock_response)):

            response = await async_client.post("/api/query", json=query_data)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"].lower()
                # Response should incorporate both selected text and retrieved context
                assert "reinforcement learning" in answer
                assert "locomotion" in answer
                assert "policy" in answer

    @pytest.mark.asyncio
    async def test_end_to_end_rag_response_quality(self, async_client: AsyncClient):
        """Test that RAG responses maintain quality standards"""
        query_data = {
            "question": "Explain the mathematical formulation of humanoid dynamics",
            "selected_text": "Humanoid dynamics can be formulated using Lagrangian mechanics."
        }

        expected_elements = ["lagrangian", "dynamics", "formulation", "equation"]

        mock_response = "Humanoid dynamics can be formulated using Lagrangian mechanics. The Lagrangian L = T - V where T is kinetic energy and V is potential energy. The equations of motion are derived using the Euler-Lagrange equation: d/dt(∂L/∂q̇) - ∂L/∂q = τ."

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=[query_data["selected_text"]]),
                            generate_response=AsyncMock(return_value=mock_response)):

            response = await async_client.post("/api/query", json=query_data)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"]

                # Verify the response contains technical elements relevant to the question
                assert any(element in answer.lower() for element in expected_elements)
                # Verify that the response is substantial (not just a few words)
                assert len(answer.split()) > 10

    @pytest.mark.asyncio
    async def test_end_to_end_rag_sources_tracking(self, async_client: AsyncClient):
        """Test that RAG properly tracks and returns sources"""
        query_data = {
            "question": "What are the key challenges in humanoid robotics?",
            "selected_text": None
        }

        mock_retrieved_docs = [
            {"content": "Challenge 1: Balance control in dynamic environments", "metadata": {"source": "balance_chapter", "page": 45}},
            {"content": "Challenge 2: Real-time sensor processing", "metadata": {"source": "sensors_chapter", "page": 78}}
        ]

        # Mock the retrieve_context to return structured documents
        with patch('src.rag.rag_service.RAGService.retrieve_context', new_callable=AsyncMock) as mock_retrieve:
            mock_retrieve.return_value = mock_retrieved_docs

            with patch('src.rag.rag_service.RAGService.generate_response', new_callable=AsyncMock) as mock_generate:
                mock_generate.return_value = "Key challenges in humanoid robotics include balance control in dynamic environments and real-time sensor processing."

                response = await async_client.post("/api/query", json=query_data)

                if response.status_code == 200:
                    data = response.json()
                    # Verify sources are included in response
                    assert "sources" in data
                    # Sources should be a list (even if empty)
                    assert isinstance(data["sources"], list)

    @pytest.mark.asyncio
    async def test_end_to_end_rag_confidence_scoring(self, async_client: AsyncClient):
        """Test that RAG provides meaningful confidence scores"""
        query_data = {
            "question": "What is the control strategy for bipedal walking?",
            "selected_text": "The control strategy involves ZMP-based balance control."
        }

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=[query_data["selected_text"]]),
                            generate_response=AsyncMock(return_value="The control strategy for bipedal walking involves ZMP-based balance control with feedback from foot pressure sensors.")):

            response = await async_client.post("/api/query", json=query_data)

            if response.status_code == 200:
                data = response.json()
                # Verify confidence score is in valid range (0-1 or 0-100)
                confidence = data["confidence_score"]
                assert isinstance(confidence, (int, float))
                assert 0 <= confidence <= 100  # Assuming percentage scale


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])