import os
from typing import Optional
import logging
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from dotenv import  load_dotenv
logger = logging.getLogger(__name__)
load_dotenv()
class VectorDBConfig:
    def __init__(self):
        self.qdrant_api_key = os.getenv("QDRANT_API_KEY")
        self.qdrant_cluster_endpoint = os.getenv("QDRANT_CLUSTER_ENDPOINT")
        self.qdrant_cluster_id = os.getenv("QDRANT_CLUSTER_ID")

        if not self.qdrant_api_key:
            raise ValueError("QDRANT_API_KEY environment variable is required")
        if not self.qdrant_cluster_endpoint:
            raise ValueError("QDRANT_CLUSTER_ENDPOINT environment variable is required")
        if not self.qdrant_cluster_id:
            raise ValueError("QDRANT_CLUSTER_ID environment variable is required")

    def create_client(self) -> QdrantClient:
        """Create a Qdrant client instance."""
        try:
            client = QdrantClient(
                url=self.qdrant_cluster_endpoint,
                api_key=self.qdrant_api_key,
                timeout=10.0
            )
            logger.info("Successfully created Qdrant client")
            return client
        except Exception as e:
            logger.error(f"Failed to create Qdrant client: {str(e)}")
            raise

# Global vector DB config instance
vector_db_config = VectorDBConfig()