from typing import List, Optional
import logging
from src.models.chunk import Chunk, ChunkCreate
from .neon_service import NeonService

logger = logging.getLogger(__name__)

class ChunkService:
    def __init__(self, neon_service: NeonService):
        self.neon_service = neon_service

    async def create_chunks(self, document_id: str, chunks: List[ChunkCreate]) -> List[str]:
        """Create multiple chunks for a document and return their IDs."""
        try:
            # Convert ChunkCreate objects to the format expected by NeonService
            chunk_data = []
            for chunk in chunks:
                chunk_data.append({
                    'content': chunk.content,
                    'position': chunk.position
                })

            chunk_ids = await self.neon_service.insert_chunks(document_id, chunk_data)
            logger.info(f"Created {len(chunk_ids)} chunks for document {document_id}")
            return chunk_ids
        except Exception as e:
            logger.error(f"Error creating chunks for document {document_id}: {str(e)}")
            raise

    async def get_chunk_by_id(self, chunk_id: str) -> Optional[Chunk]:
        """Get a chunk by its ID."""
        try:
            chunk_data = await self.neon_service.get_chunk_by_id(chunk_id)
            if chunk_data:
                return Chunk(**chunk_data)
            return None
        except Exception as e:
            logger.error(f"Error getting chunk {chunk_id}: {str(e)}")
            raise

    async def get_chunks_by_document_id(self, document_id: str) -> List[Chunk]:
        """Get all chunks for a document."""
        try:
            chunks_data = await self.neon_service.get_chunks_by_document_id(document_id)
            chunks = []
            for chunk_data in chunks_data:
                chunks.append(Chunk(**chunk_data))
            return chunks
        except Exception as e:
            logger.error(f"Error getting chunks for document {document_id}: {str(e)}")
            raise