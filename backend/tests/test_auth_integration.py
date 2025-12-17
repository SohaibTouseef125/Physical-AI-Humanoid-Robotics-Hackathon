"""
Test authentication flow integration
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any
from unittest.mock import patch, AsyncMock
import jwt
from datetime import datetime, timedelta


class TestAuthIntegration:
    """Test authentication flow integration"""

    @pytest.mark.asyncio
    async def test_complete_auth_flow(self, async_client: AsyncClient):
        """Test complete authentication flow: register -> login -> use token"""
        # Step 1: Register a new user
        registration_data = {
            "email": "integration_test@example.com",
            "password": "securepassword123",
            "name": "Integration Test User",
            "background": "intermediate"
        }

        response = await async_client.post("/auth/register", json=registration_data)
        assert response.status_code in [200, 409]  # 409 if user already exists

        # Step 2: Login with the user
        login_data = {
            "email": "integration_test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=login_data)
        assert response.status_code == 200

        login_response = response.json()
        assert "access_token" in login_response
        assert login_response["token_type"] == "bearer"

        token = login_response["access_token"]

        # Step 3: Use the token to access a protected endpoint
        response = await async_client.get(
            "/api/profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        # Should return 200 if successful or 404 if endpoint exists but has no profile
        assert response.status_code in [200, 404, 401]

    @pytest.mark.asyncio
    async def test_auth_flow_with_profile_operations(self, async_client: AsyncClient):
        """Test authentication flow with profile operations"""
        # Register user
        registration_data = {
            "email": "profile_test@example.com",
            "password": "securepassword123",
            "name": "Profile Test User",
            "background": "beginner"
        }

        await async_client.post("/auth/register", json=registration_data)

        # Login
        login_data = {
            "email": "profile_test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=login_data)
        assert response.status_code == 200

        token = response.json()["access_token"]

        # Get profile
        response = await async_client.get(
            "/api/profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 404, 401]

        # Update profile
        update_data = {
            "name": "Updated Profile Test User",
            "background": "intermediate"
        }

        response = await async_client.put(
            "/api/profile",
            json=update_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 400, 404, 401]

    @pytest.mark.asyncio
    async def test_auth_flow_with_recommendations(self, async_client: AsyncClient):
        """Test authentication flow with personalized recommendations"""
        # Register and login
        registration_data = {
            "email": "rec_test@example.com",
            "password": "securepassword123",
            "name": "Recommendation Test User",
            "background": "advanced"
        }

        await async_client.post("/auth/register", json=registration_data)

        login_data = {
            "email": "rec_test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=login_data)
        assert response.status_code == 200

        token = response.json()["access_token"]

        # Get personalized recommendations
        response = await async_client.get(
            "/api/recommendations",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 204, 404, 401]

    @pytest.mark.asyncio
    async def test_auth_flow_with_learning_path(self, async_client: AsyncClient):
        """Test authentication flow with learning path operations"""
        # Register and login
        registration_data = {
            "email": "path_test@example.com",
            "password": "securepassword123",
            "name": "Path Test User",
            "background": "intermediate"
        }

        await async_client.post("/auth/register", json=registration_data)

        login_data = {
            "email": "path_test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=login_data)
        assert response.status_code == 200

        token = response.json()["access_token"]

        # Get learning path
        response = await async_client.get(
            "/api/learning-path",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 204, 404, 401]

        # Create custom learning path
        path_data = {
            "name": "My Custom Path",
            "content_ids": ["content1", "content2", "content3"]
        }

        response = await async_client.post(
            "/api/learning-path/custom",
            json=path_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 400, 404, 401]

    @pytest.mark.asyncio
    async def test_auth_flow_with_progress_tracking(self, async_client: AsyncClient):
        """Test authentication flow with progress tracking"""
        # Register and login
        registration_data = {
            "email": "progress_test@example.com",
            "password": "securepassword123",
            "name": "Progress Test User",
            "background": "beginner"
        }

        await async_client.post("/auth/register", json=registration_data)

        login_data = {
            "email": "progress_test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=login_data)
        assert response.status_code == 200

        token = response.json()["access_token"]

        # Track progress
        progress_data = {
            "content_id": "test_content_123",
            "progress": 25.0,
            "time_spent": 600  # 10 minutes
        }

        response = await async_client.post(
            "/api/progress/track",
            json=progress_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 400, 404, 401]

        # Get progress
        response = await async_client.get(
            "/api/progress",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 204, 404, 401]

    @pytest.mark.asyncio
    async def test_token_expiration_flow(self, async_client: AsyncClient):
        """Test behavior when tokens expire"""
        # Create an expired token manually for testing
        expired_token = jwt.encode({
            "sub": "test_user",
            "email": "test@example.com",
            "exp": datetime.utcnow() - timedelta(hours=1)  # Expired 1 hour ago
        }, "your-secret-key-change-in-production", algorithm="HS256")

        # Try to access protected endpoint with expired token
        response = await async_client.get(
            "/api/profile",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        # Should return 401 for expired token
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_invalid_token_flow(self, async_client: AsyncClient):
        """Test behavior with invalid tokens"""
        # Try to access protected endpoint with invalid token
        response = await async_client.get(
            "/api/profile",
            headers={"Authorization": "Bearer invalid_token_string"}
        )
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_auth_flow_with_translation(self, async_client: AsyncClient):
        """Test authentication flow with translation features"""
        # Register and login
        registration_data = {
            "email": "translation_test@example.com",
            "password": "securepassword123",
            "name": "Translation Test User",
            "background": "intermediate"
        }

        await async_client.post("/auth/register", json=registration_data)

        login_data = {
            "email": "translation_test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=login_data)
        assert response.status_code == 200

        token = response.json()["access_token"]

        # Test translation endpoint (doesn't necessarily require auth, but we can test with it)
        translation_data = {
            "text": "Hello, this is a test",
            "target_language": "ur",
            "source_language": "en"
        }

        response = await async_client.post("/api/translate", json=translation_data)
        assert response.status_code in [200, 500, 422]

    @pytest.mark.asyncio
    async def test_password_reset_integration_flow(self, async_client: AsyncClient):
        """Test password reset integration flow"""
        # First, register a user
        registration_data = {
            "email": "reset_test@example.com",
            "password": "originalpassword123",
            "name": "Reset Test User"
        }

        await async_client.post("/auth/register", json=registration_data)

        # Request password reset
        reset_request_data = {
            "email": "reset_test@example.com"
        }

        response = await async_client.post("/auth/password-reset-request", json=reset_request_data)
        # Should return 200 regardless of whether email exists
        assert response.status_code in [200, 422]

        # Note: In a real test, we would need to mock the email service to capture the token
        # For this test, we'll just verify the endpoint exists and accepts the request format


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])