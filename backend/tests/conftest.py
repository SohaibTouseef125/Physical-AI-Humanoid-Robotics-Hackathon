"""
Test configuration and fixtures for the Physical AI & Humanoid Robotics textbook project
"""
import pytest
import asyncio
from typing import AsyncGenerator
from httpx import AsyncClient

from src.main import app
from src.database.database_manager import DatabaseManager


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for test session"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_database() -> AsyncGenerator[DatabaseManager, None]:
    """Create a test database instance"""
    db_manager = DatabaseManager()
    await db_manager.initialize()
    yield db_manager
    await db_manager.close()


@pytest.fixture(scope="function")
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async client for testing API endpoints"""
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client


@pytest.fixture(scope="function")
async def sample_user_data():
    """Sample user data for testing"""
    return {
        "email": "test@example.com",
        "password": "securepassword123",
        "name": "Test User",
        "background": "intermediate"
    }