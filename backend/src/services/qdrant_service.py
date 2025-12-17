from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Any, Optional
import os
import logging
import uuid
from dotenv import load_dotenv
load_dotenv()
logger = logging.getLogger(__name__)

class QdrantService:
    def __init__(self):
        self.url = os.getenv("QDRANT_URL")
        self.api_key = os.getenv("QDRANT_API_KEY")
        self.collection_name = os.getenv("QDRANT_COLLECTION_NAME", "documents")

        if not self.url or not self.api_key:
            raise ValueError("QDRANT_URL and QDRANT_API_KEY environment variables are required")

        self.client = QdrantClient(
            url=self.url,
            api_key=self.api_key or None,
            check_compatibility=False
        )

        self.collection_name = "documents"
        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        """Ensure the collection exists with proper configuration."""
        try:
            # Check if collection exists
            self.client.get_collection(self.collection_name)
            logger.info(f"Collection {self.collection_name} already exists")
        except:
            # Create collection if it doesn't exist
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE),  # Gemini embeddings are 768-dim
            )
            logger.info(f"Created collection {self.collection_name}")

    async def upsert_embedding(self, chunk_id: str, embedding: List[float], payload: Dict[str, Any]):
        """
        Upsert a single embedding with its payload to Qdrant.
        """
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=chunk_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
        except Exception as e:
            logger.error(f"Error upserting embedding to Qdrant: {str(e)}")
            raise

    async def search_similar(self, query_embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar embeddings in Qdrant.
        """
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                with_payload=True
            )

            return [
                {
                    "id": str(result.id),
                    "score": result.score,
                    "payload": result.payload
                }
                for result in results
            ]
        except Exception as e:
            logger.error(f"Error searching in Qdrant: {str(e)}")
            raise

    async def batch_upsert_embeddings(self, chunk_ids: List[str], embeddings: List[List[float]], payloads: List[Dict[str, Any]]):
        """
        Batch upsert multiple embeddings to Qdrant.
        """
        try:
            points = [
                models.PointStruct(
                    id=chunk_id,
                    vector=embedding,
                    payload=payload
                )
                for chunk_id, embedding, payload in zip(chunk_ids, embeddings, payloads)
            ]

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
        except Exception as e:
            logger.error(f"Error batch upserting embeddings to Qdrant: {str(e)}")
            raise