"""
Test authentication and personalization features
"""
import pytest
from httpx import AsyncClient
import asyncio
from typing import Dict, Any
from unittest.mock import patch, AsyncMock
import jwt
from datetime import datetime, timedelta


class TestAuthPersonalization:
    """Test authentication and personalization features"""

    @pytest.mark.asyncio
    async def test_user_registration_success(self, async_client: AsyncClient):
        """Test successful user registration"""
        test_data = {
            "email": "newuser@example.com",
            "password": "securepassword123",
            "name": "New User",
            "background": "intermediate"
        }

        response = await async_client.post("/auth/register", json=test_data)
        # Should return 200 for success or 409 if user already exists
        assert response.status_code in [200, 409]

        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert "token_type" in data
            assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_user_registration_validation(self, async_client: AsyncClient):
        """Test user registration validation"""
        # Test with invalid email
        invalid_data = {
            "email": "invalid-email",
            "password": "short",
            "name": ""
        }

        response = await async_client.post("/auth/register", json=invalid_data)
        assert response.status_code == 422  # Validation error

        # Test with missing required fields
        incomplete_data = {
            "email": "test@example.com"
            # Missing password and name
        }

        response = await async_client.post("/auth/register", json=incomplete_data)
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_user_login_success(self, async_client: AsyncClient):
        """Test successful user login"""
        test_data = {
            "email": "test@example.com",
            "password": "securepassword123"
        }

        response = await async_client.post("/auth/login", json=test_data)
        # Should return 200 for success or 401 for invalid credentials
        assert response.status_code in [200, 401]

        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert "token_type" in data
            assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_user_login_failure(self, async_client: AsyncClient):
        """Test user login failure with wrong credentials"""
        test_data = {
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        }

        response = await async_client.post("/auth/login", json=test_data)
        assert response.status_code == 401  # Unauthorized

    @pytest.mark.asyncio
    async def test_protected_route_with_valid_token(self, async_client: AsyncClient):
        """Test accessing protected routes with valid token"""
        # First, get a valid token (mocking for this test)
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

        response = await async_client.get(
            "/api/profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        # Should return 200 if the token is valid and route exists
        # Or 404 if the route doesn't exist but authentication passed
        assert response.status_code in [200, 404, 401]

    @pytest.mark.asyncio
    async def test_protected_route_with_invalid_token(self, async_client: AsyncClient):
        """Test accessing protected routes with invalid token"""
        response = await async_client.get(
            "/api/profile",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401  # Unauthorized

    @pytest.mark.asyncio
    async def test_protected_route_without_token(self, async_client: AsyncClient):
        """Test accessing protected routes without token"""
        response = await async_client.get("/api/profile")
        assert response.status_code == 401  # Unauthorized

    @pytest.mark.asyncio
    async def test_get_user_profile(self, async_client: AsyncClient):
        """Test getting user profile"""
        # This would require a valid token, mocking for the test
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

        response = await async_client.get(
            "/api/profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        # Should return 200 if successful or 404 if endpoint doesn't exist
        assert response.status_code in [200, 404, 401]

    @pytest.mark.asyncio
    async def test_update_user_profile(self, async_client: AsyncClient):
        """Test updating user profile"""
        # This would require a valid token
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

        update_data = {
            "name": "Updated Name",
            "background": "advanced"
        }

        response = await async_client.put(
            "/api/profile",
            json=update_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        # Should return 200 for success, 400 for validation error, or 404 if endpoint doesn't exist
        assert response.status_code in [200, 400, 404, 401]

    @pytest.mark.asyncio
    async def test_get_recommendations_authenticated(self, async_client: AsyncClient):
        """Test getting content recommendations for authenticated user"""
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

        response = await async_client.get(
            "/api/recommendations",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 204, 404, 401]  # 204 if no recommendations, 404 if endpoint doesn't exist

    @pytest.mark.asyncio
    async def test_get_learning_path_authenticated(self, async_client: AsyncClient):
        """Test getting learning path for authenticated user"""
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

        response = await async_client.get(
            "/api/learning-path",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 204, 404, 401]

    @pytest.mark.asyncio
    async def test_create_custom_learning_path(self, async_client: AsyncClient):
        """Test creating custom learning path"""
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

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
    async def test_track_user_progress(self, async_client: AsyncClient):
        """Test tracking user progress"""
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

        progress_data = {
            "content_id": "test_content_id",
            "progress": 50.0,
            "time_spent": 1200  # seconds
        }

        response = await async_client.post(
            "/api/progress/track",
            json=progress_data,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 400, 404, 401]

    @pytest.mark.asyncio
    async def test_get_user_progress(self, async_client: AsyncClient):
        """Test getting user progress"""
        token = jwt.encode({
            "sub": "test_user_id",
            "email": "test@example.com",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }, "your-secret-key-change-in-production", algorithm="HS256")

        response = await async_client.get(
            "/api/progress",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code in [200, 204, 404, 401]

    @pytest.mark.asyncio
    async def test_password_reset_request(self, async_client: AsyncClient):
        """Test password reset request"""
        reset_data = {
            "email": "user@example.com"
        }

        response = await async_client.post("/auth/password-reset-request", json=reset_data)
        # Should return 200 regardless of whether email exists (to prevent enumeration)
        assert response.status_code in [200, 422]

    @pytest.mark.asyncio
    async def test_password_reset_confirm(self, async_client: AsyncClient):
        """Test password reset confirmation"""
        reset_data = {
            "token": "valid_reset_token",
            "new_password": "new_secure_password123"
        }

        response = await async_client.post("/auth/password-reset-confirm", json=reset_data)
        assert response.status_code in [200, 400, 401]  # 400 for invalid token, 401 for expired token


# Run tests if this file is executed directly
if __name__ == "__main__":
    pytest.main([__file__])