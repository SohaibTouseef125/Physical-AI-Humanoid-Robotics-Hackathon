import asyncpg
import os
import logging
from typing import Dict, List, Optional, Tuple
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)

class NeonService:
    def __init__(self):
        database_url = os.getenv("NEON_DATABASE_URL") or os.getenv("NEON_CONN")
        if not database_url:
            raise ValueError("NEON_DATABASE_URL environment variable is required")

        self.database_url = database_url
        self.pool = None

    async def connect(self):
        """Create a connection pool to Neon Postgres."""
        try:
            self.pool = await asyncpg.create_pool(
                self.database_url,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
            # Test connection
            async with self.pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            logger.info("Connected to Neon Postgres successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Neon Postgres: {str(e)}")
            raise

    async def ensure_tables_exist(self):
        """Create required tables if they don't exist."""
        if not self.pool:
            await self.connect()

        async with self.pool.acquire() as conn:
            # Create documents table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    source_url TEXT NOT NULL UNIQUE,
                    content_hash TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)

            # Create chunks table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    content TEXT NOT NULL,
                    position INTEGER NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)

            # Create updated_at trigger
            await conn.execute("""
                CREATE OR REPLACE FUNCTION update_updated_at_column()
                RETURNS TRIGGER AS $$
                BEGIN
                    NEW updated_at = NOW();
                    RETURN NEW;
                END;
                $$ language 'plpgsql';
            """)

            # Create trigger for documents table
            await conn.execute("""
                CREATE TRIGGER update_documents_updated_at
                BEFORE UPDATE ON documents
                FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
            """)

            logger.info("Tables created/verified successfully")

    async def insert_document(self, source_url: str, content_hash: str) -> str:
        """Insert a document and return its ID."""
        if not self.pool:
            await self.connect()

        async with self.pool.acquire() as conn:
            result = await conn.fetchrow(
                """
                INSERT INTO documents (source_url, content_hash)
                VALUES ($1, $2)
                ON CONFLICT (source_url) DO UPDATE SET
                    content_hash = EXCLUDED.content_hash,
                    updated_at = NOW()
                RETURNING id
                """,
                source_url, content_hash
            )
            return str(result['id'])

    async def insert_chunks(self, document_id: str, chunks: List[Dict]) -> List[str]:
        """Insert multiple chunks and return their IDs."""
        if not self.pool:
            await self.connect()

        chunk_ids = []
        async with self.pool.acquire() as conn:
            for chunk in chunks:
                result = await conn.fetchrow(
                    """
                    INSERT INTO chunks (document_id, content, position)
                    VALUES ($1, $2, $3)
                    RETURNING id
                    """,
                    document_id, chunk['content'], chunk['position']
                )
                chunk_ids.append(str(result['id']))

        return chunk_ids

    async def get_document_by_id(self, document_id: str) -> Optional[Dict]:
        """Get a document by its ID."""
        if not self.pool:
            await self.connect()

        async with self.pool.acquire() as conn:
            result = await conn.fetchrow(
                "SELECT * FROM documents WHERE id = $1",
                document_id
            )
            if result:
                return dict(result)
            return None

    async def get_chunks_by_document_id(self, document_id: str) -> List[Dict]:
        """Get all chunks for a document."""
        if not self.pool:
            await self.connect()

        async with self.pool.acquire() as conn:
            results = await conn.fetch(
                "SELECT * FROM chunks WHERE document_id = $1 ORDER BY position",
                document_id
            )
            return [dict(row) for row in results]

    async def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict]:
        """Get a chunk by its ID."""
        if not self.pool:
            await self.connect()

        async with self.pool.acquire() as conn:
            result = await conn.fetchrow(
                "SELECT * FROM chunks WHERE id = $1",
                chunk_id
            )
            if result:
                return dict(result)
            return None

    async def test_connection(self) -> bool:
        """Test the connection to the Neon database."""
        try:
            if not self.pool:
                await self.connect()

            # Test with a simple query
            async with self.pool.acquire() as conn:
                result = await conn.fetchval("SELECT 1")
                return result == 1
        except Exception as e:
            logger.error(f"Connection test failed: {str(e)}")
            return False