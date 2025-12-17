import asyncpg
import os
from typing import Optional, Dict, Any
import logging
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)


class NeonConnector:
    """
    Connector for Neon Postgres database
    Handles user data, content metadata, and other structured data
    """
    def __init__(self):
        self.connection_string = os.getenv("NEON_DATABASE_URL") or os.getenv("NEON_CONN")
        if not self.connection_string:
            raise ValueError("NEON_DATABASE_URL environment variable is required")
        self.pool: Optional[asyncpg.Pool] = None

    async def initialize(self):
        """Initialize the database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                dsn=self.connection_string,
                min_size=1,
                max_size=10,
                command_timeout=60,
                statement_cache_size=100
            )
            logger.info("Successfully connected to Neon Postgres database")

            # Test the connection
            async with self.pool.acquire() as conn:
                await conn.fetchval("SELECT 1")

        except Exception as e:
            logger.error(f"Failed to connect to Neon Postgres: {str(e)}")
            raise

    async def close(self):
        """Close the database connection pool"""
        if self.pool:
            await self.pool.close()

    @asynccontextmanager
    async def get_connection(self):
        """Get a database connection from the pool"""
        if not self.pool:
            raise RuntimeError("Database not initialized. Call initialize() first.")

        async with self.pool.acquire() as conn:
            yield conn

    async def execute_query(self, query: str, *args) -> list:
        """Execute a SELECT query and return results"""
        async with self.get_connection() as conn:
            return await conn.fetch(query, *args)

    async def execute_command(self, command: str, *args) -> Any:
        """Execute an INSERT/UPDATE/DELETE command and return result"""
        async with self.get_connection() as conn:
            return await conn.execute(command, *args)

    async def create_tables(self):
        """Create necessary tables for the application"""
        async with self.get_connection() as conn:
            # Create users table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    username VARCHAR(255),
                    full_name VARCHAR(255),
                    hashed_password VARCHAR(255),
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    background VARCHAR(255),
                    expertise_level VARCHAR(50),
                    preferred_language VARCHAR(10) DEFAULT 'en',
                    accessibility_preferences JSONB,
                    progress_tracking JSONB,
                    learning_paths JSONB,
                    last_accessed_content VARCHAR(255),
                    last_accessed_at TIMESTAMP
                )
            """)

            # Create content table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS content (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(500) NOT NULL,
                    slug VARCHAR(500) UNIQUE NOT NULL,
                    content_type VARCHAR(100) NOT NULL,
                    content TEXT,
                    author VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    version VARCHAR(20) DEFAULT '1.0',
                    parent_id INTEGER REFERENCES content(id),
                    order_num INTEGER DEFAULT 0,
                    level INTEGER DEFAULT 0,
                    learning_objectives JSONB,
                    prerequisites JSONB,
                    estimated_reading_time INTEGER,
                    difficulty_level VARCHAR(50) DEFAULT 'intermediate',
                    citations JSONB,
                    references JSONB,
                    interactive_elements JSONB,
                    multimedia_elements JSONB,
                    tags JSONB,
                    category VARCHAR(255),
                    subcategory VARCHAR(255),
                    embedding_vector FLOAT8[], -- For similarity search
                    chunk_indices INTEGER[],
                    target_backgrounds JSONB,
                    is_published BOOLEAN DEFAULT TRUE,
                    is_archived BOOLEAN DEFAULT FALSE
                )
            """)

            # Create rag_queries table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS rag_queries (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id),
                    query_text TEXT NOT NULL,
                    query_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    selected_text TEXT,
                    context_sources JSONB,
                    context_metadata JSONB,
                    retrieved_chunks JSONB,
                    similarity_scores FLOAT8[],
                    response_text TEXT,
                    response_timestamp TIMESTAMP,
                    response_metadata JSONB,
                    response_confidence FLOAT8,
                    grounded_in_context BOOLEAN DEFAULT FALSE,
                    user_feedback TEXT,
                    feedback_score INTEGER,
                    feedback_timestamp TIMESTAMP,
                    processing_time FLOAT8,
                    model_used VARCHAR(100) DEFAULT 'gemini-pro',
                    parameters JSONB,
                    status VARCHAR(50) DEFAULT 'processed',
                    error_message TEXT,
                    query_language VARCHAR(10) DEFAULT 'en',
                    response_language VARCHAR(10) DEFAULT 'en'
                )
            """)

            # Create personalization_profiles table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS personalization_profiles (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER UNIQUE REFERENCES users(id),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    background VARCHAR(255),
                    expertise_level VARCHAR(50),
                    field_of_study VARCHAR(255),
                    professional_role VARCHAR(255),
                    learning_style VARCHAR(50),
                    preferred_pace VARCHAR(50) DEFAULT 'moderate',
                    preferred_content_format JSONB,
                    preferred_topics JSONB,
                    avoid_topics JSONB,
                    difficulty_tolerance VARCHAR(50) DEFAULT 'intermediate',
                    preferred_language VARCHAR(10) DEFAULT 'en',
                    secondary_languages JSONB,
                    completed_content JSONB,
                    in_progress_content JSONB,
                    bookmarked_content JSONB,
                    learning_path JSONB,
                    content_ratings JSONB,
                    time_spent_per_content JSONB,
                    completion_rate FLOAT8 DEFAULT 0.0,
                    adaptive_difficulty BOOLEAN DEFAULT TRUE,
                    personalized_recommendations BOOLEAN DEFAULT TRUE,
                    show_progress_tracking BOOLEAN DEFAULT TRUE,
                    accessibility_needs JSONB,
                    recommended_content JSONB,
                    last_recommended_at TIMESTAMP,
                    learning_goals JSONB,
                    target_completion_date TIMESTAMP
                )
            """)

            # Create translations table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS translations (
                    id SERIAL PRIMARY KEY,
                    source_content_id INTEGER NOT NULL,
                    source_language VARCHAR(10) DEFAULT 'en',
                    target_language VARCHAR(10) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    source_text TEXT NOT NULL,
                    translated_text TEXT NOT NULL,
                    translator VARCHAR(50) DEFAULT 'gemini',
                    translation_quality_score FLOAT8,
                    is_reviewed BOOLEAN DEFAULT FALSE,
                    reviewer VARCHAR(255),
                    reviewed_at TIMESTAMP,
                    content_type VARCHAR(100),
                    content_section VARCHAR(100),
                    model_used VARCHAR(100) DEFAULT 'gemini-pro',
                    parameters JSONB,
                    processing_time FLOAT8,
                    status VARCHAR(50) DEFAULT 'completed',
                    error_message TEXT,
                    technical_accuracy FLOAT8,
                    cultural_suitability FLOAT8,
                    context_preserved BOOLEAN DEFAULT TRUE,
                    cache_expiration TIMESTAMP,
                    times_used INTEGER DEFAULT 0,
                    last_used_at TIMESTAMP,
                    source_complexity VARCHAR(50),
                    translation_difficulty VARCHAR(50),
                    confidence_score FLOAT8
                )
            """)