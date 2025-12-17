"""
Document Chunking System for RAG

This module handles the intelligent chunking of documents for the RAG system,
ensuring that content is split in semantically meaningful ways while maintaining
context and coherence.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import re
import hashlib
from datetime import datetime
from enum import Enum

from src.processing.vectorizer import Vectorizer

logger = logging.getLogger(__name__)


class ChunkStrategy(Enum):
    """Different strategies for chunking documents"""
    RECURSIVE = "recursive"
    SEMANTIC = "semantic"
    FIXED_SIZE = "fixed_size"
    BY_HEADINGS = "by_headings"


@dataclass
class TextChunk:
    """Represents a chunk of text with metadata"""
    id: str
    text: str
    start_pos: int
    end_pos: int
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None
    score: Optional[float] = None


class DocumentChunker:
    """Handles intelligent document chunking for RAG systems"""

    def __init__(self, vectorizer: Vectorizer = None):
        self.vectorizer = vectorizer or Vectorizer()
        self.default_chunk_size = 512  # tokens or characters
        self.default_overlap = 50  # tokens or characters

    async def chunk_text_recursive(self,
                                 text: str,
                                 chunk_size: int = None,
                                 overlap: int = None,
                                 strategy: ChunkStrategy = ChunkStrategy.RECURSIVE) -> List[TextChunk]:
        """
        Recursively chunk text based on semantic boundaries

        Args:
            text: Text to chunk
            chunk_size: Maximum size of each chunk
            overlap: Overlap between chunks
            strategy: Chunking strategy to use

        Returns:
            List of TextChunk objects
        """
        if chunk_size is None:
            chunk_size = self.default_chunk_size
        if overlap is None:
            overlap = self.default_overlap

        if strategy == ChunkStrategy.FIXED_SIZE:
            return self._chunk_by_fixed_size(text, chunk_size, overlap)
        elif strategy == ChunkStrategy.BY_HEADINGS:
            return self._chunk_by_headings(text, chunk_size, overlap)
        else:
            # Default to recursive chunking with semantic boundaries
            return self._chunk_by_semantic_boundaries(text, chunk_size, overlap)

    def _chunk_by_fixed_size(self, text: str, chunk_size: int, overlap: int) -> List[TextChunk]:
        """Chunk text by fixed size"""
        chunks = []
        words = text.split()

        start_idx = 0
        chunk_id = 0

        while start_idx < len(words):
            end_idx = start_idx + chunk_size
            chunk_words = words[start_idx:end_idx]
            chunk_text = " ".join(chunk_words)

            chunk = TextChunk(
                id=f"chunk_{chunk_id}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}",
                text=chunk_text,
                start_pos=start_idx,
                end_pos=end_idx,
                metadata={
                    "chunk_type": "fixed_size",
                    "position": chunk_id,
                    "original_length": len(text),
                    "chunk_length": len(chunk_text)
                }
            )

            chunks.append(chunk)
            chunk_id += 1

            # Move to next chunk with overlap
            start_idx = end_idx - overlap

            # Ensure we don't get stuck in infinite loop
            if start_idx >= len(words) - overlap and end_idx < len(words):
                start_idx = len(words) - chunk_size
                if start_idx < end_idx:
                    break

        return chunks

    def _chunk_by_headings(self, text: str, max_chunk_size: int, overlap: int) -> List[TextChunk]:
        """Chunk text based on headings and semantic boundaries"""
        # Split by common heading patterns
        heading_pattern = r'^(#{1,6}\s+.*)|(\*{2}.+\*{2})|(__.+__)'
        lines = text.split('\n')

        chunks = []
        current_chunk = []
        current_chunk_size = 0
        chunk_id = 0

        for line in lines:
            line_size = len(line.split())  # Approximate token count

            # If this line is a heading and we have content, start a new chunk
            if re.match(heading_pattern, line.strip()) and current_chunk:
                if current_chunk:
                    chunk_text = '\n'.join(current_chunk)
                    if len(chunk_text.strip()) > 0:  # Only create chunk if not empty
                        chunk = TextChunk(
                            id=f"chunk_{chunk_id}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}",
                            text=chunk_text,
                            start_pos=sum(len(c.text.split()) for c in chunks) if chunks else 0,
                            end_pos=sum(len(c.text.split()) for c in chunks) + len(chunk_text.split()),
                            metadata={
                                "chunk_type": "heading_based",
                                "position": chunk_id,
                                "has_heading": bool(re.match(heading_pattern, chunk_text.strip().split('\n')[0]))
                            }
                        )
                        chunks.append(chunk)
                        chunk_id += 1

                current_chunk = [line]
                current_chunk_size = line_size
            else:
                # Add line to current chunk if it doesn't exceed max size
                if current_chunk_size + line_size <= max_chunk_size or not current_chunk:
                    current_chunk.append(line)
                    current_chunk_size += line_size
                else:
                    # Create a chunk with current content
                    chunk_text = '\n'.join(current_chunk)
                    chunk = TextChunk(
                        id=f"chunk_{chunk_id}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}",
                        text=chunk_text,
                        start_pos=sum(len(c.text.split()) for c in chunks) if chunks else 0,
                        end_pos=sum(len(c.text.split()) for c in chunks) + len(chunk_text.split()),
                        metadata={
                            "chunk_type": "heading_based",
                            "position": chunk_id,
                            "has_heading": bool(re.match(heading_pattern, chunk_text.strip().split('\n')[0] if chunk_text.strip().split('\n') else ['']))
                        }
                    )
                    chunks.append(chunk)
                    chunk_id += 1

                    # Start new chunk with current line
                    current_chunk = [line]
                    current_chunk_size = line_size

        # Add the last chunk if it has content
        if current_chunk:
            chunk_text = '\n'.join(current_chunk)
            if len(chunk_text.strip()) > 0:
                chunk = TextChunk(
                    id=f"chunk_{chunk_id}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}",
                    text=chunk_text,
                    start_pos=sum(len(c.text.split()) for c in chunks) if chunks else 0,
                    end_pos=sum(len(c.text.split()) for c in chunks) + len(chunk_text.split()),
                    metadata={
                        "chunk_type": "heading_based",
                        "position": chunk_id,
                        "has_heading": bool(re.match(heading_pattern, chunk_text.strip().split('\n')[0] if chunk_text.strip().split('\n') else ['']))
                    }
                )
                chunks.append(chunk)

        return chunks

    def _chunk_by_semantic_boundaries(self, text: str, max_chunk_size: int, overlap: int) -> List[TextChunk]:
        """Chunk text based on semantic boundaries like sentences and paragraphs"""
        # Split into sentences first
        sentence_pattern = r'[.!?]+\s+'
        sentences = re.split(sentence_pattern, text)

        # Reattach sentence endings
        sentences_with_endings = []
        sentence_matches = list(re.finditer(sentence_pattern, text))

        if sentence_matches:
            start = 0
            for i, match in enumerate(sentence_matches):
                sentence = text[start:match.start()] + match.group().strip()
                sentences_with_endings.append(sentence)
                start = match.end()

            # Add the last part if it exists
            if start < len(text):
                sentences_with_endings.append(text[start:])
        else:
            # If no sentence endings found, treat the whole text as one chunk
            sentences_with_endings = [text]

        chunks = []
        current_chunk = []
        current_chunk_size = 0
        chunk_id = 0

        for sentence in sentences_with_endings:
            sentence_size = len(sentence.split())

            if current_chunk_size + sentence_size <= max_chunk_size:
                current_chunk.append(sentence)
                current_chunk_size += sentence_size
            else:
                # Create a chunk with current content
                chunk_text = ' '.join(current_chunk)
                chunk = TextChunk(
                    id=f"chunk_{chunk_id}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}",
                    text=chunk_text,
                    start_pos=0,  # Would need to calculate actual positions
                    end_pos=0,
                    metadata={
                        "chunk_type": "semantic",
                        "position": chunk_id,
                        "sentence_count": len(current_chunk)
                    }
                )
                chunks.append(chunk)
                chunk_id += 1

                # Start new chunk - if sentence is too long, split it
                if sentence_size > max_chunk_size:
                    # Split the long sentence into smaller chunks
                    words = sentence.split()
                    temp_chunk_start = 0
                    while temp_chunk_start < len(words):
                        temp_chunk_end = min(temp_chunk_start + max_chunk_size, len(words))
                        temp_chunk_text = ' '.join(words[temp_chunk_start:temp_chunk_end])
                        chunk = TextChunk(
                            id=f"chunk_{chunk_id}_{hashlib.md5(temp_chunk_text.encode()).hexdigest()[:8]}",
                            text=temp_chunk_text,
                            start_pos=0,
                            end_pos=0,
                            metadata={
                                "chunk_type": "semantic_split",
                                "position": chunk_id,
                                "original_sentence_split": True
                            }
                        )
                        chunks.append(chunk)
                        chunk_id += 1
                        temp_chunk_start = temp_chunk_end
                else:
                    current_chunk = [sentence]
                    current_chunk_size = sentence_size

        # Add the last chunk if it has content
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            if len(chunk_text.strip()) > 0:
                chunk = TextChunk(
                    id=f"chunk_{chunk_id}_{hashlib.md5(chunk_text.encode()).hexdigest()[:8]}",
                    text=chunk_text,
                    start_pos=0,
                    end_pos=0,
                    metadata={
                        "chunk_type": "semantic",
                        "position": chunk_id,
                        "sentence_count": len(current_chunk)
                    }
                )
                chunks.append(chunk)

        return chunks

    async def embed_chunks(self, chunks: List[TextChunk]) -> List[TextChunk]:
        """Generate embeddings for text chunks"""
        logger.info(f"Generating embeddings for {len(chunks)} chunks")

        # Extract text from chunks for batch processing
        texts = [chunk.text for chunk in chunks]

        # Generate embeddings in batch
        embeddings = await self.vectorizer.generate_embeddings_batch(texts)

        # Update chunks with embeddings
        updated_chunks = []
        for i, chunk in enumerate(chunks):
            updated_chunk = TextChunk(
                id=chunk.id,
                text=chunk.text,
                start_pos=chunk.start_pos,
                end_pos=chunk.end_pos,
                metadata=chunk.metadata,
                embedding=embeddings[i] if i < len(embeddings) else None,
                score=chunk.score
            )
            updated_chunks.append(updated_chunk)

        successful_embeddings = sum(1 for chunk in updated_chunks if chunk.embedding is not None)
        logger.info(f"Successfully embedded {successful_embeddings}/{len(chunks)} chunks")

        return updated_chunks

    async def chunk_and_embed(self,
                            text: str,
                            chunk_size: int = None,
                            overlap: int = None,
                            strategy: ChunkStrategy = ChunkStrategy.RECURSIVE,
                            metadata: Dict[str, Any] = None) -> List[TextChunk]:
        """
        Chunk text and generate embeddings in one step

        Args:
            text: Text to chunk and embed
            chunk_size: Maximum size of each chunk
            overlap: Overlap between chunks
            strategy: Chunking strategy to use
            metadata: Additional metadata to include

        Returns:
            List of TextChunk objects with embeddings
        """
        logger.info(f"Chunking and embedding text of length {len(text)}")

        # Chunk the text
        chunks = await self.chunk_text_recursive(text, chunk_size, overlap, strategy)

        # Add metadata to each chunk
        if metadata:
            for chunk in chunks:
                chunk.metadata.update(metadata)

        # Generate embeddings
        embedded_chunks = await self.embed_chunks(chunks)

        logger.info(f"Completed chunking and embedding: {len(embedded_chunks)} chunks created")

        return embedded_chunks

    def calculate_chunk_statistics(self, chunks: List[TextChunk]) -> Dict[str, Any]:
        """Calculate statistics about the chunks"""
        if not chunks:
            return {}

        text_lengths = [len(chunk.text) for chunk in chunks]
        token_counts = [len(chunk.text.split()) for chunk in chunks]

        stats = {
            "total_chunks": len(chunks),
            "avg_text_length": sum(text_lengths) / len(text_lengths) if text_lengths else 0,
            "max_text_length": max(text_lengths) if text_lengths else 0,
            "min_text_length": min(text_lengths) if text_lengths else 0,
            "avg_token_count": sum(token_counts) / len(token_counts) if token_counts else 0,
            "total_tokens": sum(token_counts),
            "chunk_types": {},
            "strategy_used": "mixed"  # Would be more specific in a real implementation
        }

        # Count chunk types
        for chunk in chunks:
            chunk_type = chunk.metadata.get("chunk_type", "unknown")
            stats["chunk_types"][chunk_type] = stats["chunk_types"].get(chunk_type, 0) + 1

        return stats


# Example usage and testing
async def main():
    """Example usage of the document chunker"""
    chunker = DocumentChunker()

    sample_text = """
    # Introduction to Physical AI

    Physical AI represents a paradigm shift in artificial intelligence research.
    Unlike traditional AI that operates in digital domains, Physical AI systems
    must understand and manipulate the real world with all its complexities.

    ## Key Principles

    The core principles of Physical AI include embodied cognition, real-time
    interaction, and uncertainty management. These principles guide the design
    of intelligent physical systems.

    Real-time interaction is crucial for Physical AI systems. They must operate
    continuously, sensing, reasoning, and acting in response to a dynamic
    environment. This differs significantly from batch-processing AI systems.
    """

    # Test different chunking strategies
    strategies = [ChunkStrategy.FIXED_SIZE, ChunkStrategy.BY_HEADINGS, ChunkStrategy.RECURSIVE]

    for strategy in strategies:
        print(f"\n--- Testing {strategy.value} strategy ---")
        chunks = await chunker.chunk_text_recursive(sample_text, strategy=strategy)
        print(f"Number of chunks: {len(chunks)}")
        for i, chunk in enumerate(chunks[:2]):  # Show first 2 chunks
            print(f"Chunk {i+1}: {len(chunk.text)} chars, {len(chunk.text.split())} tokens")
            print(f"Content preview: {chunk.text[:100]}...")
            print()


if __name__ == "__main__":
    asyncio.run(main())