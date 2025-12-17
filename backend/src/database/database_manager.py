import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from .neon_connector import NeonConnector
from .qdrant_connector import QdrantConnector

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Main database manager that handles both Neon Postgres and Qdrant connections
    Provides unified interface for all database operations
    """
    def __init__(self):
        self.neon_connector = NeonConnector()
        self.qdrant_connector = QdrantConnector()
        self._initialized = False

    async def initialize(self):
        """Initialize both database connections"""
        if self._initialized:
            return

        logger.info("Initializing database connections...")
        await self.neon_connector.initialize()
        await self.qdrant_connector.initialize()
        await self.neon_connector.create_tables()
        self._initialized = True
        logger.info("Database connections initialized successfully")

    async def close(self):
        """Close both database connections"""
        await self.neon_connector.close()
        await self.qdrant_connector.close()
        self._initialized = False

    # Neon Postgres methods
    async def execute_query(self, query: str, *args) -> list:
        """Execute a SELECT query on Neon Postgres"""
        return await self.neon_connector.execute_query(query, *args)

    async def execute_command(self, command: str, *args) -> Any:
        """Execute an INSERT/UPDATE/DELETE command on Neon Postgres"""
        return await self.neon_connector.execute_command(command, *args)

    # Qdrant methods
    async def store_vector(self, content_id: str, vector: List[float], payload: Dict[str, Any]) -> bool:
        """Store a vector in Qdrant"""
        return await self.qdrant_connector.store_vector(content_id, vector, payload)

    async def search_similar(self, query_vector: List[float], limit: int = 5,
                           filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Search for similar vectors in Qdrant"""
        return await self.qdrant_connector.search_similar(query_vector, limit, filters)

    async def delete_vector(self, content_id: str) -> bool:
        """Delete a vector from Qdrant"""
        return await self.qdrant_connector.delete_vector(content_id)

    async def get_vector(self, content_id: str) -> Optional[Dict[str, Any]]:
        """Get a vector from Qdrant"""
        return await self.qdrant_connector.get_vector(content_id)

    # User management methods
    async def create_user(self, user: 'User') -> bool:
        """Create a new user in the database"""
        try:
            query = """
                INSERT INTO users (
                    id, email, hashed_password, salt, name, background,
                    created_at, updated_at
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            """
            await self.neon_connector.execute_command(
                query,
                user.id,
                user.email,
                user.hashed_password,
                user.salt,
                user.name,
                user.background,
                user.created_at,
                user.updated_at
            )
            return True
        except Exception as e:
            logger.error(f"Failed to create user: {str(e)}")
            return False

    async def get_user_by_email(self, email: str) -> Optional['User']:
        """Get a user by email"""
        try:
            query = "SELECT * FROM users WHERE email = $1"
            result = await self.neon_connector.execute_query(query, email)
            if result:
                from src.models.user import User
                user_data = dict(result[0])
                return User(**user_data)
            return None
        except Exception as e:
            logger.error(f"Failed to get user by email: {str(e)}")
            return None

    async def get_user_by_id(self, user_id: str) -> Optional['User']:
        """Get a user by ID"""
        try:
            query = "SELECT * FROM users WHERE id = $1"
            result = await self.neon_connector.execute_query(query, user_id)
            if result:
                from src.models.user import User
                user_data = dict(result[0])
                return User(**user_data)
            return None
        except Exception as e:
            logger.error(f"Failed to get user by ID: {str(e)}")
            return None

    async def update_user(self, user_id: str, **kwargs) -> bool:
        """Update user information"""
        try:
            # Build dynamic update query
            set_parts = []
            values = []
            for key, value in kwargs.items():
                if key in ['name', 'background']:
                    set_parts.append(f"{key} = ${len(values) + 1}")
                    values.append(value)

            if not set_parts:
                return False

            # Add updated_at timestamp
            set_parts.append("updated_at = $" + str(len(values) + 1))
            values.append(datetime.utcnow())

            # Add user_id as the last parameter
            set_clause = ", ".join(set_parts)
            query = f"UPDATE users SET {set_clause} WHERE id = ${len(values)}"

            # Add user_id to values list
            values.append(user_id)

            await self.neon_connector.execute_command(query, *values)
            return True
        except Exception as e:
            logger.error(f"Failed to update user: {str(e)}")
            return False

    # Unified methods that might use both databases
    async def store_content_with_vector(self, content_id: str, content_data: Dict[str, Any],
                                      vector: List[float]) -> bool:
        """Store content in Neon and vector in Qdrant"""
        try:
            # Store content in Neon Postgres
            content_query = """
                INSERT INTO content (
                    title, slug, content_type, content, author, learning_objectives,
                    prerequisites, estimated_reading_time, difficulty_level, citations,
                    references, interactive_elements, multimedia_elements, tags,
                    category, subcategory, target_backgrounds
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17)
                RETURNING id
            """

            content_result = await self.neon_connector.execute_command(
                content_query,
                content_data.get('title'),
                content_data.get('slug'),
                content_data.get('content_type'),
                content_data.get('content'),
                content_data.get('author'),
                content_data.get('learning_objectives'),
                content_data.get('prerequisites'),
                content_data.get('estimated_reading_time'),
                content_data.get('difficulty_level'),
                content_data.get('citations'),
                content_data.get('references'),
                content_data.get('interactive_elements'),
                content_data.get('multimedia_elements'),
                content_data.get('tags'),
                content_data.get('category'),
                content_data.get('subcategory'),
                content_data.get('target_backgrounds')
            )

            # Extract the content ID from the result
            actual_content_id = str(content_result.split()[-1])  # Get the returned ID

            # Store vector in Qdrant
            formatted_payload = await self.qdrant_connector.create_payload_schema(actual_content_id, content_data)
            vector_success = await self.qdrant_connector.store_vector(actual_content_id, vector, formatted_payload)

            return vector_success
        except Exception as e:
            logger.error(f"Failed to store content with vector: {str(e)}")
            return False

    async def search_content_by_vector(self, query_vector: List[float], limit: int = 5,
                                     filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Search for content using vector similarity and return full content details"""
        try:
            # First, search in Qdrant to get relevant content IDs
            vector_results = await self.qdrant_connector.search_similar(query_vector, limit, filters)

            if not vector_results:
                return []

            # Extract content IDs
            content_ids = [result['id'] for result in vector_results]

            # Fetch full content details from Neon Postgres
            placeholders = ','.join([f'${i+1}' for i in range(len(content_ids))])
            query = f"""
                SELECT * FROM content
                WHERE id = ANY(ARRAY[{placeholders}])
                AND is_published = TRUE
                AND is_archived = FALSE
            """

            content_details = await self.neon_connector.execute_query(query, *content_ids)

            # Combine vector scores with content details
            result_map = {str(row['id']): dict(row) for row in content_details}
            combined_results = []

            for vector_result in vector_results:
                content_id = str(vector_result['id'])
                if content_id in result_map:
                    combined_result = result_map[content_id].copy()
                    combined_result['similarity_score'] = vector_result['score']
                    combined_result['payload'] = vector_result['payload']
                    combined_results.append(combined_result)

            return combined_results
        except Exception as e:
            logger.error(f"Failed to search content by vector: {str(e)}")
            return []


# Global instance
_db_manager: Optional[DatabaseManager] = None


async def get_db() -> DatabaseManager:
    """Get the global database manager instance"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
        await _db_manager.initialize()
    return _db_manager


async def get_vector_db() -> QdrantConnector:
    """Get the Qdrant connector directly"""
    db_manager = await get_db()
    return db_manager.qdrant_connector