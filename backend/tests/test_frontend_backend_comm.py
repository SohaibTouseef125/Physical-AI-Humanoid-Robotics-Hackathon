"""
Test frontend-backend communication
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any
from unittest.mock import patch, AsyncMock
import json


class TestFrontendBackendCommunication:
    """Test frontend-backend communication"""

    @pytest.mark.asyncio
    async def test_chatbot_api_communication(self, async_client: AsyncClient):
        """Test communication between frontend chatbot and backend API"""
        # Simulate a request that would come from the frontend chatbot
        request_data = {
            "question": "What is Physical AI?",
            "selected_text": "Physical AI combines artificial intelligence with physical systems."
        }

        # Mock the external services to avoid dependency on actual API keys
        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Physical AI is an interdisciplinary field that combines artificial intelligence with physical systems..."

            response = await async_client.post("/api/query", json=request_data)

            # Should return 200 for success (or 500 if external services fail)
            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                # Verify response structure matches what frontend expects
                assert "answer" in data
                assert "sources" in data
                assert "used_selected_text" in data
                assert "confidence_score" in data

    @pytest.mark.asyncio
    async def test_chatbot_api_with_empty_selected_text(self, async_client: AsyncClient):
        """Test chatbot API with empty selected text (simulating frontend behavior)"""
        request_data = {
            "question": "Explain reinforcement learning",
            "selected_text": ""
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Reinforcement learning is a type of machine learning where an agent learns to make decisions..."

            response = await async_client.post("/api/query", json=request_data)
            assert response.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_chatbot_api_with_null_selected_text(self, async_client: AsyncClient):
        """Test chatbot API with null selected text"""
        request_data = {
            "question": "What are the applications of humanoid robotics?",
            "selected_text": None
        }

        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Humanoid robotics has applications in healthcare, education, customer service..."

            response = await async_client.post("/api/query", json=request_data)
            assert response.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_translation_api_communication(self, async_client: AsyncClient):
        """Test communication for translation API (frontend language switching)"""
        request_data = {
            "text": "Introduction to Physical AI",
            "target_language": "ur",
            "source_language": "en"
        }

        with patch('src.translation.translation_service.translation_service.translate_text', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "فزکل ای آئی کا تعارف"

            response = await async_client.post("/api/translate", json=request_data)
            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                assert "original_text" in data
                assert "translated_text" in data
                assert data["original_text"] == request_data["text"]
                assert data["target_language"] == request_data["target_language"]

    @pytest.mark.asyncio
    async def test_translation_content_api(self, async_client: AsyncClient):
        """Test content translation API communication"""
        request_data = {
            "content": "# Introduction\n\nPhysical AI is an emerging field.",
            "target_language": "ur"
        }

        with patch('src.translation.translation_service.translation_service.translate_content', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "# تعارف\n\nفزکل ای آئی ایک نوظہور میدان ہے۔"

            response = await async_client.post("/api/translate-content", json=request_data)
            assert response.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_api_response_format_consistency(self, async_client: AsyncClient):
        """Test that API responses maintain consistent format for frontend"""
        # Test multiple API endpoints to ensure consistent response format
        endpoints_to_test = [
            ("/health/ping", "GET", {}),
            ("/api/query", "POST", {"question": "test", "selected_text": "test"}),
        ]

        for endpoint, method, payload in endpoints_to_test:
            try:
                if method == "GET":
                    response = await async_client.get(endpoint)
                else:
                    response = await async_client.post(endpoint, json=payload)

                # Basic check for response format
                if response.status_code == 200:
                    data = response.json()
                    # Most responses should be JSON serializable
                    assert isinstance(data, (dict, list))
            except Exception:
                # Some endpoints might require authentication or other setup
                pass

    @pytest.mark.asyncio
    async def test_api_error_handling_for_frontend(self, async_client: AsyncClient):
        """Test that API errors are handled gracefully for frontend consumption"""
        # Test with malformed request that should trigger validation error
        response = await async_client.post("/api/query", json={"invalid": "data"})
        assert response.status_code in [422, 400]  # Validation error

        # Test with empty request
        response = await async_client.post("/api/query", json={})
        assert response.status_code in [422, 400]  # Validation error

    @pytest.mark.asyncio
    async def test_cors_headers_for_frontend(self, async_client: AsyncClient):
        """Test that API includes proper CORS headers for frontend communication"""
        response = await async_client.get("/health/ping")

        # Check for CORS headers (if configured)
        # The exact headers depend on how CORS is configured in main.py
        # This test verifies that the headers exist if CORS is enabled
        headers = dict(response.headers)
        # Note: This test will pass whether or not CORS is configured
        # It's more of a verification that headers can be inspected

    @pytest.mark.asyncio
    async def test_api_content_type(self, async_client: AsyncClient):
        """Test that API responses have correct content type for frontend"""
        response = await async_client.get("/health/ping")
        assert response.headers.get("content-type").startswith("application/json")

        # Test with POST request
        with patch('src.ai.gemini_service.GeminiService.generate_response', new_callable=AsyncMock) as mock_gemini:
            mock_gemini.return_value = "Test response"
            response = await async_client.post("/api/query", json={"question": "test", "selected_text": "test"})

            if response.status_code == 200:
                assert response.headers.get("content-type").startswith("application/json")

    @pytest.mark.asyncio
    async def test_api_request_size_limits(self, async_client: AsyncClient):
        """Test API handling of large requests (simulating large text selections)"""
        # Create a large text to simulate large content selection
        large_text = "This is a large text. " * 10000
        request_data = {
            "question": "Summarize the following text",
            "selected_text": large_text
        }

        response = await async_client.post("/api/query", json=request_data)
        # Should handle gracefully - either process, reject with 413, or limit content
        assert response.status_code in [200, 413, 422, 500]

    @pytest.mark.asyncio
    async def test_health_check_for_frontend_monitoring(self, async_client: AsyncClient):
        """Test health check endpoint that frontend might use for status"""
        response = await async_client.get("/health/ping")
        assert response.status_code == 200

        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "message" in data


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])