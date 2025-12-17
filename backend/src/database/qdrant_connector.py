import os
from typing import Optional, List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams
import logging

logger = logging.getLogger(__name__)


class QdrantConnector:
    """
    Connector for Qdrant vector database
    Handles vector storage and similarity search for RAG system
    """
    def __init__(self):
        self.api_key = os.getenv("QDRANT_API_KEY")
        self.cluster_endpoint = os.getenv("QDRANT_CLUSTER_ENDPOINT")
        self.cluster_id = os.getenv("QDRANT_CLUSTER_ID")

        if not self.api_key:
            raise ValueError("QDRANT_API_KEY environment variable is required")
        if not self.cluster_endpoint:
            raise ValueError("QDRANT_CLUSTER_ENDPOINT environment variable is required")

        # Initialize Qdrant client
        self.client = QdrantClient(
            url=self.cluster_endpoint,
            api_key=self.api_key,
            timeout=10
        )

        # Define collection names
        self.textbook_content_collection = "textbook_content"
        self.vector_size = 768  # Assuming using a model that produces 768-dim vectors

    async def initialize(self):
        """Initialize the Qdrant collections"""
        try:
            # Check if collections exist, if not create them
            collections = await self.client.get_collections()
            collection_names = [collection.name for collection in collections.collections]

            # Create textbook content collection if it doesn't exist
            if self.textbook_content_collection not in collection_names:
                await self.client.create_collection(
                    collection_name=self.textbook_content_collection,
                    vectors_config=VectorParams(
                        size=self.vector_size,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"Created Qdrant collection: {self.textbook_content_collection}")
            else:
                logger.info(f"Qdrant collection {self.textbook_content_collection} already exists")

            logger.info("Successfully connected to Qdrant vector database")
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {str(e)}")
            raise

    async def close(self):
        """Close the Qdrant client connection"""
        # QdrantClient doesn't have a specific close method
        pass

    async def store_vector(self,
                          content_id: str,
                          vector: List[float],
                          payload: Dict[str, Any]) -> bool:
        """Store a vector with its payload in Qdrant"""
        try:
            await self.client.upsert(
                collection_name=self.textbook_content_collection,
                points=[
                    models.PointStruct(
                        id=content_id,
                        vector=vector,
                        payload=payload
                    )
                ]
            )
            return True
        except Exception as e:
            logger.error(f"Failed to store vector: {str(e)}")
            return False

    async def search_similar(self,
                           query_vector: List[float],
                           limit: int = 5,
                           filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Search for similar vectors in Qdrant"""
        try:
            # Convert filters to Qdrant filter format
            qdrant_filters = None
            if filters:
                filter_conditions = []
                for key, value in filters.items():
                    if isinstance(value, list):
                        # Handle array-like filters
                        filter_conditions.append(
                            models.FieldCondition(
                                key=key,
                                match=models.MatchAny(any=value)
                            )
                        )
                    else:
                        filter_conditions.append(
                            models.FieldCondition(
                                key=key,
                                match=models.MatchValue(value=value)
                            )
                        )

                if filter_conditions:
                    qdrant_filters = models.Filter(
                        must=filter_conditions
                    )

            results = await self.client.search(
                collection_name=self.textbook_content_collection,
                query_vector=query_vector,
                limit=limit,
                query_filter=qdrant_filters,
                with_payload=True,
                with_vectors=False
            )

            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'id': result.id,
                    'score': result.score,
                    'payload': result.payload
                })

            return formatted_results
        except Exception as e:
            logger.error(f"Failed to search similar vectors: {str(e)}")
            return []

    async def delete_vector(self, content_id: str) -> bool:
        """Delete a vector from Qdrant by ID"""
        try:
            await self.client.delete(
                collection_name=self.textbook_content_collection,
                points_selector=models.PointIdsList(
                    points=[content_id]
                )
            )
            return True
        except Exception as e:
            logger.error(f"Failed to delete vector: {str(e)}")
            return False

    async def get_vector(self, content_id: str) -> Optional[Dict[str, Any]]:
        """Get a vector by ID from Qdrant"""
        try:
            records = await self.client.retrieve(
                collection_name=self.textbook_content_collection,
                ids=[content_id],
                with_payload=True,
                with_vectors=True
            )

            if records:
                record = records[0]
                return {
                    'id': record.id,
                    'vector': record.vector,
                    'payload': record.payload
                }
            return None
        except Exception as e:
            logger.error(f"Failed to get vector: {str(e)}")
            return None

    async def store_vectors(self, points: List[Dict], collection_name: str = None) -> bool:
        """Store multiple vectors in Qdrant"""
        if collection_name is None:
            collection_name = self.textbook_content_collection

        try:
            qdrant_points = []
            for point in points:
                qdrant_points.append(
                    models.PointStruct(
                        id=point["id"],
                        vector=point["vector"],
                        payload=point["payload"]
                    )
                )

            await self.client.upsert(
                collection_name=collection_name,
                points=qdrant_points
            )
            return True
        except Exception as e:
            logger.error(f"Failed to store vectors: {str(e)}")
            return False

    async def search_with_content_filter(self,
                                       query_vector: List[float],
                                       limit: int = 5,
                                       content_id: Optional[str] = None,
                                       section: Optional[str] = None,
                                       chapter: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for similar vectors with specific content filters"""
        try:
            # Build filter conditions
            filter_conditions = []

            if content_id:
                filter_conditions.append(
                    models.FieldCondition(
                        key="content_id",
                        match=models.MatchValue(value=content_id)
                    )
                )

            if section:
                filter_conditions.append(
                    models.FieldCondition(
                        key="section",
                        match=models.MatchValue(value=section)
                    )
                )

            if chapter:
                filter_conditions.append(
                    models.FieldCondition(
                        key="chapter",
                        match=models.MatchValue(value=chapter)
                    )
                )

            qdrant_filter = None
            if filter_conditions:
                qdrant_filter = models.Filter(must=filter_conditions)

            results = await self.client.search(
                collection_name=self.textbook_content_collection,
                query_vector=query_vector,
                limit=limit,
                query_filter=qdrant_filter,
                with_payload=True,
                with_vectors=False
            )

            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'id': result.id,
                    'score': result.score,
                    'payload': result.payload
                })

            return formatted_results
        except Exception as e:
            logger.error(f"Failed to search with content filter: {str(e)}")
            return []

    async def get_all_vectors_count(self, collection_name: str = None) -> int:
        """Get the total count of vectors in a collection"""
        if collection_name is None:
            collection_name = self.textbook_content_collection

        try:
            collection_info = await self.client.get_collection(collection_name)
            return collection_info.points_count
        except Exception as e:
            logger.error(f"Failed to get vector count: {str(e)}")
            return 0

    async def delete_collection(self, collection_name: str = None) -> bool:
        """Delete an entire collection (use with caution!)"""
        if collection_name is None:
            collection_name = self.textbook_content_collection

        try:
            await self.client.delete_collection(collection_name)
            logger.info(f"Deleted collection: {collection_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to delete collection: {str(e)}")
            return False

    async def create_payload_schema(self, content_id: str, payload: Dict[str, Any]):
        """Helper to create a properly formatted payload for Qdrant"""
        # Ensure the payload is properly formatted for Qdrant
        formatted_payload = {
            "content_id": content_id,
            "title": payload.get("title", ""),
            "content": payload.get("content", ""),
            "category": payload.get("category", ""),
            "subcategory": payload.get("subcategory", ""),
            "tags": payload.get("tags", []),
            "difficulty_level": payload.get("difficulty_level", "intermediate"),
            "target_backgrounds": payload.get("target_backgrounds", []),
            "created_at": payload.get("created_at", ""),
            "updated_at": payload.get("updated_at", ""),
            "chunk_index": payload.get("chunk_index", 0),
            "source_document": payload.get("source_document", ""),
            "section": payload.get("section", ""),
            "chapter": payload.get("chapter", ""),
            "source_url": payload.get("source_url", ""),
            "start_idx": payload.get("start_idx", 0),
            "end_idx": payload.get("end_idx", 0),
        }
        return formatted_payload