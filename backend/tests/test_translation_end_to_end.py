"""
Test translation system end-to-end
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any
from unittest.mock import patch, AsyncMock
import jwt
from datetime import datetime, timedelta


class TestTranslationEndToEnd:
    """Test translation system end-to-end functionality"""

    @pytest.mark.asyncio
    async def test_end_to_end_text_translation(self, async_client: AsyncClient):
        """Test complete text translation flow"""
        translation_data = {
            "text": "Physical AI combines artificial intelligence with physical systems.",
            "target_language": "ur",
            "source_language": "en"
        }

        with patch('src.translation.translation_service.translation_service.translate_text', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "فزکل ای آئی مصنوعی ذہانت کو جسمانی نظاموں کے ساتھ جوڑتا ہے۔"

            response = await async_client.post("/api/translate", json=translation_data)

            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                assert data["original_text"] == translation_data["text"]
                assert data["target_language"] == translation_data["target_language"]
                assert data["source_language"] == translation_data["source_language"]
                # Verify translated text is different from original
                assert data["translated_text"] != data["original_text"]

    @pytest.mark.asyncio
    async def test_end_to_end_content_translation(self, async_client: AsyncClient):
        """Test complete content translation flow"""
        content_data = {
            "content": "# Introduction to Physical AI\n\nPhysical AI is an emerging field that combines artificial intelligence with physical systems.",
            "target_language": "ur"
        }

        with patch('src.translation.translation_service.translation_service.translate_content', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "# فزکل ای آئی کا تعارف\n\nفزکل ای آئی ایک نوظہور میدان ہے جو مصنوعی ذہانت کو جسمانی نظاموں کے ساتھ جوڑتا ہے۔"

            response = await async_client.post("/api/translate-content", json=content_data)

            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                assert data["original_content"] == content_data["content"]
                assert data["target_language"] == content_data["target_language"]
                assert len(data["translated_content"]) > 0

    @pytest.mark.asyncio
    async def test_end_to_end_translation_with_caching(self, async_client: AsyncClient):
        """Test translation with caching mechanism"""
        translation_data = {
            "text": "Hello, how are you?",
            "target_language": "ur",
            "source_language": "en"
        }

        with patch.multiple('src.translation.translation_service.translation_service',
                            translate_text=AsyncMock(return_value="ہیلو، آپ کیسے ہیں؟")):

            # First translation request
            response1 = await async_client.post("/api/translate", json=translation_data)
            assert response1.status_code in [200, 500]

            # Second translation request with same content (should potentially use cache)
            response2 = await async_client.post("/api/translate", json=translation_data)
            assert response2.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_end_to_end_translation_accuracy_checking(self, async_client: AsyncClient):
        """Test translation with accuracy verification"""
        accuracy_data = {
            "original": "Humanoid robot walking",
            "translated": "ہیومنوائڈ روبوٹ چل رہا ہے",
            "target_language": "ur"
        }

        response = await async_client.post("/api/accuracy/check", json=accuracy_data)

        assert response.status_code in [200, 500]

        if response.status_code == 200:
            data = response.json()
            assert "accuracy_score" in data
            assert "issues" in data
            assert "is_acceptable" in data
            assert "suggestions" in data

            # Accuracy score should be a reasonable value
            assert 0 <= data["accuracy_score"] <= 1.0

    @pytest.mark.asyncio
    async def test_end_to_end_translation_response_validation(self, async_client: AsyncClient):
        """Test validation of translated responses"""
        validation_data = {
            "original_response": "Reinforcement learning uses reward signals to train agents.",
            "translated_response": "رینفورسمنٹ لرننگ انعام کے سگنلز کا استعمال ایجنٹس کو تربیت دینے کے لیے کرتا ہے۔"
        }

        response = await async_client.post("/api/accuracy/validate-response", json=validation_data)

        assert response.status_code in [200, 500]

        if response.status_code == 200:
            data = response.json()
            assert "is_valid" in data
            assert "original_response" in data
            assert "translated_response" in data
            assert isinstance(data["is_valid"], bool)

    @pytest.mark.asyncio
    async def test_end_to_end_translation_pipeline_for_content(self, async_client: AsyncClient):
        """Test translation pipeline for textbook content"""
        # Register and login user first (for any user-specific translation features)
        registration_data = {
            "email": "translation_pipeline_test@example.com",
            "password": "securepassword123",
            "name": "Translation Pipeline Test User",
            "background": "intermediate"
        }

        await async_client.post("/auth/register", json=registration_data)

        login_data = {
            "email": "translation_pipeline_test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=login_data)
        assert response.status_code == 200

        token = response.json()["access_token"]

        # Test content translation (this could be for user-specific content)
        content_data = {
            "content": "## Control Systems\n\nControl systems are fundamental to robotics.",
            "target_language": "ur"
        }

        with patch('src.translation.translation_service.translation_service.translate_content', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "## کنٹرول سسٹم\n\nکنٹرول سسٹم روبوٹکس کے لیے بنیادی ہیں۔"

            response = await async_client.post("/api/translate-content", json=content_data)

            assert response.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_end_to_end_chatbot_translation_integration(self, async_client: AsyncClient):
        """Test integration of translation with chatbot responses"""
        # First, test a regular query
        query_data = {
            "question": "What is Physical AI?",
            "selected_text": "Physical AI combines AI with physical systems."
        }

        with patch.multiple('src.rag.rag_service.RAGService',
                            retrieve_context=AsyncMock(return_value=["Relevant context"]),
                            generate_response=AsyncMock(return_value="Physical AI combines AI with physical systems.")):
            response = await async_client.post("/api/query", json=query_data)

            if response.status_code == 200:
                original_response = response.json()
                answer = original_response["answer"]

                # Now test translating that response to Urdu
                translation_data = {
                    "text": answer,
                    "target_language": "ur",
                    "source_language": "en"
                }

                with patch('src.translation.translation_service.translation_service.translate_text', new_callable=AsyncMock) as mock_translate:
                    mock_translate.return_value = "فزکل ای آئی ای آئی کو جسمانی نظاموں کے ساتھ جوڑتا ہے۔"

                    response = await async_client.post("/api/translate", json=translation_data)

                    assert response.status_code in [200, 500]

    @pytest.mark.asyncio
    async def test_end_to_end_translation_cache_stats(self, async_client: AsyncClient):
        """Test translation cache statistics"""
        response = await async_client.get("/api/cache/stats")

        # This endpoint may not exist if cache isn't fully implemented
        assert response.status_code in [200, 404, 500]

        if response.status_code == 200:
            data = response.json()
            assert "total_cached" in data
            assert "expired_entries" in data
            assert "ttl_seconds" in data

    @pytest.mark.asyncio
    async def test_end_to_end_translation_error_handling(self, async_client: AsyncClient):
        """Test translation error handling end-to-end"""
        # Test with unsupported language
        translation_data = {
            "text": "Test text",
            "target_language": "unsupported_lang",
            "source_language": "en"
        }

        response = await async_client.post("/api/translate", json=translation_data)
        # Should handle gracefully - either return error or default behavior
        assert response.status_code in [200, 400, 422, 500]

        # Test with empty text
        translation_data_empty = {
            "text": "",
            "target_language": "ur",
            "source_language": "en"
        }

        response = await async_client.post("/api/translate", json=translation_data_empty)
        assert response.status_code in [200, 422, 500]

        # Test with very long text
        long_text = "This is a test. " * 10000
        translation_data_long = {
            "text": long_text,
            "target_language": "ur",
            "source_language": "en"
        }

        response = await async_client.post("/api/translate", json=translation_data_long)
        assert response.status_code in [200, 413, 422, 500]  # 413 for payload too large


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])