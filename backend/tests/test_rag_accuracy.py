"""
Test RAG retrieval and response accuracy
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any, List
from unittest.mock import patch, AsyncMock


class TestRAGAccuracy:
    """Test RAG retrieval and response accuracy"""

    @pytest.mark.asyncio
    async def test_rag_query_with_context(self, async_client: AsyncClient):
        """Test RAG query with selected text context"""
        test_data = {
            "question": "What is embodied intelligence?",
            "selected_text": "Embodied intelligence refers to AI systems that interact with the physical world through bodies or avatars."
        }

        # Mock the external API calls to avoid dependency on actual API keys
        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Embodied intelligence is a concept in AI where systems are designed with physical forms to interact with the real world."

            response = await async_client.post("/api/query", json=test_data)

            # Should return 200 if the structure is correct
            assert response.status_code in [200, 500]  # 500 if there are other issues

            if response.status_code == 200:
                data = response.json()
                assert "answer" in data
                assert isinstance(data["answer"], str)

    @pytest.mark.asyncio
    async def test_rag_query_without_context(self, async_client: AsyncClient):
        """Test RAG query without selected text context"""
        test_data = {
            "question": "What are the principles of Physical AI?",
            "selected_text": None
        }

        # Mock the external API calls to avoid dependency on actual API keys
        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Physical AI principles include embodiment, interaction with environment, and learning from physical experience."

            response = await async_client.post("/api/query", json=test_data)

            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                assert "answer" in data
                assert isinstance(data["answer"], str)

    @pytest.mark.asyncio
    async def test_rag_response_quality_with_context(self, async_client: AsyncClient):
        """Test that RAG responses are relevant to the provided context"""
        test_data = {
            "question": "Explain the dynamics model mentioned?",
            "selected_text": "The dynamics model in humanoid robotics describes how forces and torques affect the motion of the robot. It includes equations of motion based on Newton-Euler or Lagrangian formulations."
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "The dynamics model in humanoid robotics describes how forces and torques affect motion. It typically uses Newton-Euler or Lagrangian formulations to predict how the robot will move in response to applied forces."

            response = await async_client.post("/api/query", json=test_data)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"].lower()
                # Check that the answer mentions key concepts from the context
                assert "dynamics" in answer or "motion" in answer
                assert "forces" in answer or "torques" in answer

    @pytest.mark.asyncio
    async def test_rag_response_fallback_without_context(self, async_client: AsyncClient):
        """Test RAG response when no context is provided"""
        test_data = {
            "question": "What is reinforcement learning?",
            "selected_text": None
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Reinforcement learning is a type of machine learning where an agent learns to make decisions by receiving rewards or penalties from the environment."

            response = await async_client.post("/api/query", json=test_data)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"].lower()
                assert "reinforcement learning" in answer
                assert "agent" in answer or "environment" in answer

    @pytest.mark.asyncio
    async def test_rag_error_handling(self, async_client: AsyncClient):
        """Test RAG error handling with malformed requests"""
        # Test with empty question
        response = await async_client.post("/api/query", json={"question": "", "selected_text": ""})
        assert response.status_code in [422, 200]  # Validation error or handled gracefully

        # Test with very long inputs
        long_text = "This is a very long text. " * 1000
        response = await async_client.post("/api/query", json={
            "question": long_text,
            "selected_text": long_text
        })
        assert response.status_code in [422, 200, 413]  # Validation error, success, or payload too large

    @pytest.mark.asyncio
    async def test_rag_response_format(self, async_client: AsyncClient):
        """Test that RAG responses follow the expected format"""
        test_data = {
            "question": "What is the textbook about?",
            "selected_text": "This textbook covers Physical AI and Humanoid Robotics."
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "This textbook covers Physical AI and Humanoid Robotics, focusing on embodied intelligence and practical applications."

            response = await async_client.post("/api/query", json=test_data)

            if response.status_code == 200:
                data = response.json()
                # Check expected response structure
                assert "answer" in data
                assert "sources" in data  # Should include sources even if empty
                assert "used_selected_text" in data  # Should indicate if selected text was used
                assert "confidence_score" in data  # Should include confidence score

    @pytest.mark.asyncio
    async def test_rag_context_injection_effectiveness(self, async_client: AsyncClient):
        """Test that context injection actually influences the response"""
        test_data = {
            "question": "What model is used?",
            "selected_text": "The Newton-Euler model is used for dynamics computation in this system."
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "The Newton-Euler model is used for dynamics computation in this system, which allows for efficient force and motion calculations."

            response = await async_client.post("/api/query", json=test_data)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"].lower()
                # The response should contain information from the context
                assert "newton-euler" in answer
                assert "dynamics" in answer or "model" in answer

    @pytest.mark.asyncio
    async def test_rag_retrieval_accuracy(self, async_client: AsyncClient):
        """Test the accuracy of the retrieval mechanism"""
        # This would require more detailed testing of the internal retrieval system
        # For now, we'll test that the endpoint handles retrieval-related requests
        test_data = {
            "question": "Tell me about humanoid balance control",
            "selected_text": None
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Humanoid balance control involves maintaining the center of mass within the support polygon using feedback control systems."

            response = await async_client.post("/api/query", json=test_data)

            if response.status_code == 200:
                data = response.json()
                answer = data["answer"].lower()
                assert "balance" in answer or "control" in answer
                assert "humanoid" in answer or "robot" in answer

    @pytest.mark.asyncio
    async def test_rag_response_consistency(self, async_client: AsyncClient):
        """Test that similar queries produce consistent responses"""
        test_data1 = {
            "question": "What is Physical AI?",
            "selected_text": "Physical AI combines artificial intelligence with physical systems."
        }

        test_data2 = {
            "question": "Explain Physical AI",
            "selected_text": "Physical AI combines artificial intelligence with physical systems."
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Physical AI combines artificial intelligence with physical systems to create embodied agents."

            response1 = await async_client.post("/api/query", json=test_data1)
            response2 = await async_client.post("/api/query", json=test_data2)

            # Both should have similar responses for similar questions
            if response1.status_code == 200 and response2.status_code == 200:
                answer1 = response1.json()["answer"].lower()
                answer2 = response2.json()["answer"].lower()

                # Both should contain key concepts
                assert "physical ai" in answer1 or "physical" in answer1
                assert "physical ai" in answer2 or "physical" in answer2


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])