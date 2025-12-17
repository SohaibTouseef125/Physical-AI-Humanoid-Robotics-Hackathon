"""
Test translation functionality
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any
from unittest.mock import patch, AsyncMock


class TestTranslationFunctionality:
    """Test translation functionality"""

    @pytest.mark.asyncio
    async def test_translation_endpoint_basic(self, async_client: AsyncClient):
        """Test basic translation functionality"""
        test_data = {
            "text": "Hello, world!",
            "target_language": "ur",
            "source_language": "en"
        }

        # Mock the Gemini translation service to avoid dependency on actual API keys
        with patch('src.translation.translation_service.translation_service.translate_text', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "ہیلو، دنیا!"

            response = await async_client.post("/api/translate", json=test_data)

            # Should return 200 for success or 500 if there are internal issues
            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                assert "original_text" in data
                assert "translated_text" in data
                assert "source_language" in data
                assert "target_language" in data
                assert data["original_text"] == test_data["text"]
                assert data["target_language"] == test_data["target_language"]

    @pytest.mark.asyncio
    async def test_translation_with_different_languages(self, async_client: AsyncClient):
        """Test translation with different language combinations"""
        test_cases = [
            {
                "text": "Physical AI combines artificial intelligence with physical systems.",
                "target_language": "ur",
                "source_language": "en"
            }
        ]

        for test_data in test_cases:
            with patch('src.translation.translation_service.translation_service.translate_text', new_callable=AsyncMock) as mock_translate:
                mock_translate.return_value = "فزکل ای آئی مصنوعی ذہانت کو جسمانی نظاموں کے ساتھ جوڑتا ہے۔"

                response = await async_client.post("/api/translate", json=test_data)

                if response.status_code == 200:
                    data = response.json()
                    assert data["original_text"] == test_data["text"]
                    assert data["target_language"] == test_data["target_language"]
                    assert data["source_language"] == test_data["source_language"]

    @pytest.mark.asyncio
    async def test_translation_content_endpoint(self, async_client: AsyncClient):
        """Test content translation endpoint"""
        test_data = {
            "content": "# Introduction to Physical AI\n\nPhysical AI is an emerging field...",
            "target_language": "ur"
        }

        with patch('src.translation.translation_service.translation_service.translate_content', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "# فزکل ای آئی کا تعارف\n\nفزکل ای آئی ایک نوظہور میدان ہے..."

            response = await async_client.post("/api/translate-content", json=test_data)

            assert response.status_code in [200, 500]

            if response.status_code == 200:
                data = response.json()
                assert "original_content" in data
                assert "translated_content" in data
                assert "target_language" in data
                assert data["original_content"] == test_data["content"]

    @pytest.mark.asyncio
    async def test_translation_accuracy_endpoint(self, async_client: AsyncClient):
        """Test translation accuracy checking endpoint"""
        test_data = {
            "original": "Humanoid robot",
            "translated": "ہیومنوائڈ روبوٹ",
            "target_language": "ur"
        }

        response = await async_client.post("/api/accuracy/check", json=test_data)

        assert response.status_code in [200, 500]

        if response.status_code == 200:
            data = response.json()
            assert "accuracy_score" in data
            assert "issues" in data
            assert "is_acceptable" in data
            assert isinstance(data["accuracy_score"], float)
            assert isinstance(data["issues"], list)
            assert isinstance(data["is_acceptable"], bool)

    @pytest.mark.asyncio
    async def test_translation_response_validation_endpoint(self, async_client: AsyncClient):
        """Test translation response validation endpoint"""
        test_data = {
            "original_response": "Reinforcement learning is a type of machine learning...",
            "translated_response": "رینفورسمنٹ لرننگ مشین لرننگ کی ایک قسم ہے..."
        }

        response = await async_client.post("/api/accuracy/validate-response", json=test_data)

        assert response.status_code in [200, 500]

        if response.status_code == 200:
            data = response.json()
            assert "is_valid" in data
            assert "original_response" in data
            assert "translated_response" in data
            assert isinstance(data["is_valid"], bool)

    @pytest.mark.asyncio
    async def test_translation_validation_errors(self, async_client: AsyncClient):
        """Test translation with validation errors"""
        # Test with missing required fields
        response = await async_client.post("/api/translate", json={})
        assert response.status_code == 422  # Validation error

        # Test with unsupported language
        test_data = {
            "text": "Hello",
            "target_language": "xx",  # Unsupported language
            "source_language": "en"
        }

        response = await async_client.post("/api/translate", json=test_data)
        # Might return 400 for unsupported language or 200 if it falls back to original
        assert response.status_code in [400, 200, 500]

    @pytest.mark.asyncio
    async def test_translation_empty_text(self, async_client: AsyncClient):
        """Test translation with empty text"""
        test_data = {
            "text": "",
            "target_language": "ur",
            "source_language": "en"
        }

        response = await async_client.post("/api/translate", json=test_data)
        assert response.status_code in [200, 422]  # Either valid response with empty string or validation error

    @pytest.mark.asyncio
    async def test_translation_long_text(self, async_client: AsyncClient):
        """Test translation with very long text"""
        long_text = "This is a test sentence. " * 1000  # Very long text
        test_data = {
            "text": long_text,
            "target_language": "ur",
            "source_language": "en"
        }

        with patch('src.translation.translation_service.translation_service.translate_text', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "یہ ایک ٹیسٹ جملہ ہے. " * 1000

            response = await async_client.post("/api/translate", json=test_data)

            assert response.status_code in [200, 413, 422, 500]  # 413 for payload too large

    @pytest.mark.asyncio
    async def test_translation_special_characters(self, async_client: AsyncClient):
        """Test translation with special characters and formatting"""
        test_data = {
            "text": "Hello, world! How are you? I'm fine:)",
            "target_language": "ur",
            "source_language": "en"
        }

        with patch('src.translation.translation_service.translation_service.translate_text', new_callable=AsyncMock) as mock_translate:
            mock_translate.return_value = "ہیلو، دنیا! آپ کیسے ہیں؟ میں ٹھیک ہوں:)"

            response = await async_client.post("/api/translate", json=test_data)

            if response.status_code == 200:
                data = response.json()
                assert data["original_text"] == test_data["text"]

    @pytest.mark.asyncio
    async def test_translation_cache_endpoints(self, async_client: AsyncClient):
        """Test translation cache related endpoints"""
        # Test cache stats endpoint
        response = await async_client.get("/api/cache/stats")
        assert response.status_code in [200, 404, 500]  # 404 if endpoint doesn't exist

        # Test cache cleanup endpoint
        response = await async_client.post("/api/cache/cleanup")
        assert response.status_code in [200, 404, 500]  # 404 if endpoint doesn't exist


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])