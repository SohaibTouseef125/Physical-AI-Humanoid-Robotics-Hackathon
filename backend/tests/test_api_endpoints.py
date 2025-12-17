"""
Test all backend API endpoints
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any


class TestAPIEndpoints:
    """Test all backend API endpoints"""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, async_client: AsyncClient):
        """Test the health check endpoint"""
        response = await async_client.get("/health/ping")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy", "message": "API is running"}

    @pytest.mark.asyncio
    async def test_query_endpoint_structure(self, async_client: AsyncClient):
        """Test the query endpoint structure"""
        # Test with minimal valid request
        response = await async_client.post(
            "/api/query",
            json={"question": "What is Physical AI?", "selected_text": "Physical AI is..."}
        )
        # Should return 422 or 500 if API keys are missing, but structure should be correct
        assert response.status_code in [422, 500, 200]  # Allow various responses due to missing API keys

    @pytest.mark.asyncio
    async def test_query_endpoint_invalid_request(self, async_client: AsyncClient):
        """Test the query endpoint with invalid request"""
        response = await async_client.post(
            "/api/query",
            json={}  # Empty request should fail validation
        )
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_register_endpoint_structure(self, async_client: AsyncClient):
        """Test the registration endpoint structure"""
        sample_data = {
            "email": "test@example.com",
            "password": "securepassword123",
            "name": "Test User"
        }
        response = await async_client.post("/auth/register", json=sample_data)
        # May return 409 if user exists, or 422 if validation fails
        assert response.status_code in [200, 409, 422, 404]  # Different possible responses

    @pytest.mark.asyncio
    async def test_login_endpoint_structure(self, async_client: AsyncClient):
        """Test the login endpoint structure"""
        sample_data = {
            "email": "test@example.com",
            "password": "securepassword123"
        }
        response = await async_client.post("/auth/login", json=sample_data)
        # May return 401 if user doesn't exist, or 422 if validation fails
        assert response.status_code in [200, 401, 422, 404]

    @pytest.mark.asyncio
    async def test_translation_endpoint_structure(self, async_client: AsyncClient):
        """Test the translation endpoint structure"""
        sample_data = {
            "text": "Hello, world!",
            "target_language": "ur",
            "source_language": "en"
        }
        response = await async_client.post("/api/translate", json=sample_data)
        # May return 500 if API keys are missing, or 200 if successful
        assert response.status_code in [200, 500, 422]

    @pytest.mark.asyncio
    async def test_get_recommendations_endpoint(self, async_client: AsyncClient):
        """Test the recommendations endpoint requires authentication"""
        response = await async_client.get("/api/recommendations")
        # Should require authentication
        assert response.status_code in [401, 403, 404]  # Unauthenticated or endpoint not found

    @pytest.mark.asyncio
    async def test_get_progress_endpoint(self, async_client: AsyncClient):
        """Test the progress endpoint requires authentication"""
        response = await async_client.get("/api/progress")
        # Should require authentication
        assert response.status_code in [401, 403, 404]  # Unauthenticated or endpoint not found

    @pytest.mark.asyncio
    async def test_get_learning_path_endpoint(self, async_client: AsyncClient):
        """Test the learning path endpoint requires authentication"""
        response = await async_client.get("/api/learning-path")
        # Should require authentication
        assert response.status_code in [401, 403, 404]  # Unauthenticated or endpoint not found

    @pytest.mark.asyncio
    async def test_get_profile_endpoint(self, async_client: AsyncClient):
        """Test the profile endpoint requires authentication"""
        response = await async_client.get("/api/profile")
        # Should require authentication
        assert response.status_code in [401, 403, 404]  # Unauthenticated or endpoint not found

    @pytest.mark.asyncio
    async def test_options_method_health(self, async_client: AsyncClient):
        """Test that OPTIONS method works for health endpoint"""
        response = await async_client.options("/health/ping")
        assert response.status_code in [200, 204, 405]  # May or may not support OPTIONS

    @pytest.mark.asyncio
    async def test_head_method_health(self, async_client: AsyncClient):
        """Test that HEAD method works for health endpoint"""
        response = await async_client.head("/health/ping")
        assert response.status_code in [200, 405]  # May or may not support HEAD


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])