from typing import List, Optional
import logging
from src.models.document import Document, DocumentCreate
from .neon_service import NeonService

logger = logging.getLogger(__name__)

class DocumentService:
    def __init__(self, neon_service: NeonService):
        self.neon_service = neon_service

    async def create_document(self, document_create: DocumentCreate) -> str:
        """Create a new document and return its ID."""
        try:
            document_id = await self.neon_service.insert_document(
                document_create.source_url,
                document_create.content_hash
            )
            logger.info(f"Created document with ID: {document_id}")
            return document_id
        except Exception as e:
            logger.error(f"Error creating document: {str(e)}")
            raise

    async def get_document_by_id(self, document_id: str) -> Optional[Document]:
        """Get a document by its ID."""
        try:
            document_data = await self.neon_service.get_document_by_id(document_id)
            if document_data:
                return Document(**document_data)
            return None
        except Exception as e:
            logger.error(f"Error getting document {document_id}: {str(e)}")
            raise

    async def get_all_documents(self) -> List[Document]:
        """Get all documents."""
        # This would require a new method in NeonService to get all documents
        # For now, this is a placeholder
        logger.warning("get_all_documents not fully implemented")
        return []