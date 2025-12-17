import asyncio
import hashlib
from typing import List, Dict, Any
import logging
from pathlib import Path

from .services.gemini_service import GeminiService
from .services.qdrant_service import QdrantService
from .services.neon_service import NeonService

logger = logging.getLogger(__name__)

class DocumentIngestionWorker:
    def __init__(self, gemini_service: GeminiService, qdrant_service: QdrantService, neon_service: NeonService):
        self.gemini_service = gemini_service
        self.qdrant_service = qdrant_service
        self.neon_service = neon_service

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks.
        """
        chunks = []
        start = 0
        position = 0

        while start < len(text):
            # Find a good breaking point (try to break at sentence or paragraph boundary)
            end = start + chunk_size

            if end >= len(text):
                end = len(text)
            else:
                # Try to find a sentence boundary
                temp_text = text[start:end + 100]  # Look ahead a bit
                sentence_break = temp_text.rfind('. ')
                if sentence_break != -1 and sentence_break > chunk_size // 2:
                    end = start + sentence_break + 1
                else:
                    # Try to find a paragraph boundary
                    para_break = temp_text.rfind('\n\n')
                    if para_break != -1 and para_break > chunk_size // 2:
                        end = start + para_break + 2
                    else:
                        # Just take the chunk_size
                        end = start + chunk_size

            chunk_text = text[start:end].strip()
            if chunk_text:  # Only add non-empty chunks
                chunks.append({
                    'content': chunk_text,
                    'position': position
                })
                position += 1

            # Move start position with overlap
            start = end - overlap if end < len(text) else end

        return chunks

    async def process_document(self, source_url: str, content: str, chapter: str = None):
        """
        Process a single document: chunk it, create embeddings, and store in both Qdrant and Neon.
        """
        try:
            # Calculate content hash
            content_hash = hashlib.sha256(content.encode()).hexdigest()

            # Insert document into Neon
            document_id = await self.neon_service.insert_document(source_url, content_hash)

            # Chunk the content
            chunks = self.chunk_text(content)
            logger.info(f"Chunked document into {len(chunks)} chunks")

            # Process each chunk
            chunk_ids = []
            embeddings = []
            payloads = []

            for i, chunk in enumerate(chunks):
                # Generate embedding for the chunk
                embedding = await self.gemini_service.generate_embeddings(chunk['content'])

                # Create payload for Qdrant
                payload = {
                    'doc_id': document_id,
                    'chapter': chapter or 'unknown',
                    'source_url': source_url,
                    'text_snippet': chunk['content'][:200] + '...' if len(chunk['content']) > 200 else chunk['content']
                }

                chunk_ids.append(f"{document_id}_{i}")
                embeddings.append(embedding)
                payloads.append(payload)

            # Store embeddings in Qdrant
            await self.qdrant_service.batch_upsert_embeddings(chunk_ids, embeddings, payloads)

            # Store chunks in Neon
            neon_chunk_ids = await self.neon_service.insert_chunks(document_id, chunks)

            logger.info(f"Successfully processed document {document_id} with {len(chunks)} chunks")

        except Exception as e:
            logger.error(f"Error processing document {source_url}: {str(e)}")
            raise

    async def process_file(self, file_path: str, source_url: str = None):
        """
        Process a file (PDF, text, etc.) and ingest it into the system.
        """
        if not source_url:
            source_url = f"file://{file_path}"

        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        await self.process_document(source_url, content)

    async def process_text(self, source_url: str, text: str, chapter: str = None):
        """
        Process raw text and ingest it into the system.
        """
        await self.process_document(source_url, text, chapter)

    async def process_directory(self, directory_path: str, file_extensions: List[str] = ['.txt', '.md']):
        """
        Process all files in a directory with specified extensions.
        """
        directory = Path(directory_path)
        files = []

        for ext in file_extensions:
            files.extend(directory.glob(f"*{ext}"))

        for file_path in files:
            logger.info(f"Processing file: {file_path}")
            await self.process_file(str(file_path))