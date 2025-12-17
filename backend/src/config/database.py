import os
import asyncpg
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class DatabaseConfig:
    def __init__(self):
        self.neon_conn = os.getenv("NEON_DATABASE_URL") or os.getenv("NEON_CONN")
        if not self.neon_conn:
            raise ValueError("NEON_DATABASE_URL environment variable is required")

    async def create_connection_pool(self):
        """Create a connection pool for Neon Postgres."""
        try:
            pool = await asyncpg.create_pool(
                dsn=self.neon_conn,
                min_size=5,
                max_size=20,
                command_timeout=60,
            )
            logger.info("Successfully created database connection pool")
            return pool
        except Exception as e:
            logger.error(f"Failed to create database connection pool: {str(e)}")
            raise

# Global database config instance
db_config = DatabaseConfig()