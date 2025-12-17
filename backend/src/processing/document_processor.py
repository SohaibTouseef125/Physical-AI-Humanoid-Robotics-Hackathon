"""
Document Processing and Vectorization Pipeline for RAG System

This module handles the processing of textbook content for the RAG system,
including document loading, chunking, and vectorization for storage in Qdrant.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import hashlib
from dataclasses import dataclass

from src.models.content import TextbookContent
from src.database.qdrant_connector import QdrantConnector
from src.database.neon_connector import NeonConnector

logger = logging.getLogger(__name__)


@dataclass
class DocumentChunk:
    """Represents a chunk of processed document content"""
    id: str
    content: str
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None


class DocumentProcessor:
    """Handles document processing for RAG system"""

    def __init__(self, qdrant_connector: QdrantConnector, neon_connector: NeonConnector):
        self.qdrant_connector = qdrant_connector
        self.neon_connector = neon_connector
        self.chunk_size = 512  # tokens or characters
        self.chunk_overlap = 50  # tokens or characters

    async def process_textbook_content(self, content: TextbookContent) -> List[DocumentChunk]:
        """
        Process textbook content into searchable chunks for RAG

        Args:
            content: TextbookContent object to process

        Returns:
            List of DocumentChunk objects ready for vectorization
        """
        logger.info(f"Processing content: {content.title}")

        # Extract text from content
        text = self._extract_text_from_content(content)

        # Chunk the text
        chunks = self._chunk_text(text, content)

        # Generate embeddings for each chunk
        processed_chunks = []
        for chunk in chunks:
            embedding = await self._generate_embedding(chunk.content)
            chunk.embedding = embedding
            processed_chunks.append(chunk)

        logger.info(f"Processed {len(processed_chunks)} chunks from content: {content.title}")
        return processed_chunks

    def _extract_text_from_content(self, content: TextbookContent) -> str:
        """Extract plain text from textbook content"""
        text_parts = []

        if content.title:
            text_parts.append(content.title)
        if content.description:
            text_parts.append(content.description)
        if content.content:
            text_parts.append(content.content)
        if content.learning_objectives:
            text_parts.append("Learning Objectives: " + "; ".join(content.learning_objectives))
        if content.key_concepts:
            text_parts.append("Key Concepts: " + "; ".join(content.key_concepts))
        if content.citations:
            text_parts.append("Citations: " + "; ".join(content.citations))

        return "\n\n".join(text_parts)

    def _chunk_text(self, text: str, content: TextbookContent) -> List[DocumentChunk]:
        """Split text into overlapping chunks"""
        chunks = []

        # Simple sliding window approach for chunking
        words = text.split()
        start_idx = 0

        while start_idx < len(words):
            end_idx = start_idx + self.chunk_size

            # Extract chunk
            chunk_words = words[start_idx:end_idx]
            chunk_text = " ".join(chunk_words)

            # Generate unique ID for the chunk
            chunk_id = self._generate_chunk_id(content.id, start_idx, chunk_text)

            # Create metadata
            metadata = {
                "content_id": content.id,
                "title": content.title,
                "section": content.section,
                "chapter": content.chapter,
                "start_idx": start_idx,
                "end_idx": end_idx,
                "source_url": content.source_url,
                "created_at": content.created_at.isoformat() if content.created_at else None,
                "updated_at": content.updated_at.isoformat() if content.updated_at else None,
            }

            chunk = DocumentChunk(
                id=chunk_id,
                content=chunk_text,
                metadata=metadata
            )

            chunks.append(chunk)

            # Move to next chunk with overlap
            start_idx = end_idx - self.chunk_overlap

            # If we're near the end, make sure to include the last chunk
            if start_idx >= len(words) - self.chunk_overlap and end_idx < len(words):
                start_idx = len(words) - self.chunk_size
                if start_idx < end_idx:  # Ensure we don't duplicate the last chunk
                    continue
                break

        return chunks

    def _generate_chunk_id(self, content_id: str, start_idx: int, chunk_text: str) -> str:
        """Generate a unique ID for a chunk"""
        text_hash = hashlib.md5(chunk_text.encode()).hexdigest()[:8]
        return f"{content_id}_{start_idx}_{text_hash}"

    async def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using a model (placeholder implementation)"""
        # This would typically call an embedding API like OpenAI or a local model
        # For now, we'll simulate with a placeholder that would connect to an embedding service
        # In a real implementation, this would call Gemini or another embedding service

        # Placeholder: return a mock embedding (in real implementation, this would be actual vector)
        # For demonstration, we'll return a simple hash-based vector
        text_hash = hashlib.md5(text.encode()).hexdigest()
        # Convert hex to a simple vector representation (this is just for demo)
        embedding = [int(text_hash[i:i+2], 16) / 255.0 for i in range(0, min(128, len(text_hash)), 2)]
        # Ensure we have the right dimension (typically 768, 1536, etc. for real models)
        embedding = (embedding * (1536 // len(embedding) + 1))[:1536]  # Pad/truncate to 1536 dimensions

        return embedding

    async def store_chunks(self, chunks: List[DocumentChunk], collection_name: str = "textbook_content"):
        """Store processed chunks in Qdrant vector database"""
        logger.info(f"Storing {len(chunks)} chunks in Qdrant collection: {collection_name}")

        points = []
        for chunk in chunks:
            points.append({
                "id": chunk.id,
                "vector": chunk.embedding,
                "payload": {
                    "content": chunk.content,
                    **chunk.metadata
                }
            })

        # Store in Qdrant
        await self.qdrant_connector.store_vectors(points, collection_name)
        logger.info(f"Successfully stored {len(chunks)} chunks in Qdrant")

    async def process_and_store_content(self, content: TextbookContent) -> bool:
        """
        Process textbook content and store in vector database

        Args:
            content: TextbookContent object to process and store

        Returns:
            True if successful, False otherwise
        """
        try:
            # Process the content into chunks
            chunks = await self.process_textbook_content(content)

            # Store chunks in vector database
            await self.store_chunks(chunks)

            logger.info(f"Successfully processed and stored content: {content.title}")
            return True

        except Exception as e:
            logger.error(f"Error processing content {content.title}: {str(e)}")
            return False

    async def process_all_content(self):
        """Process all textbook content in the database"""
        logger.info("Starting bulk processing of all textbook content")

        # Get all textbook content from Neon database
        all_content = await self.neon_connector.get_all_content()

        success_count = 0
        total_count = len(all_content)

        for content in all_content:
            if await self.process_and_store_content(content):
                success_count += 1
            else:
                logger.error(f"Failed to process content: {content.title}")

        logger.info(f"Completed bulk processing: {success_count}/{total_count} successful")
        return success_count, total_count


# Example usage and testing
async def main():
    """Example usage of the document processor"""
    # This would typically be called from the main application
    # For now, just show the structure
    pass


if __name__ == "__main__":
    asyncio.run(main())