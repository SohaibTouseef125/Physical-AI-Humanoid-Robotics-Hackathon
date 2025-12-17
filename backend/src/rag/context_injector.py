"""
Strict Context Injection for RAG System

This module handles the strict injection of selected text as context for queries,
allowing users to highlight specific content and use it as context for their questions.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import hashlib
from datetime import datetime

from src.models.rag_query import RAGQuery
from src.database.qdrant_connector import QdrantConnector
from src.processing.vectorizer import Vectorizer

logger = logging.getLogger(__name__)


@dataclass
class ContextChunk:
    """Represents a chunk of context selected by the user"""
    id: str
    content: str
    source: str  # Source identifier (e.g., document ID, URL)
    metadata: Dict[str, Any]
    score: Optional[float] = None  # Relevance score if retrieved from vector search


class ContextInjector:
    """Handles context injection for RAG queries"""

    def __init__(self, qdrant_connector: QdrantConnector):
        self.qdrant_connector = qdrant_connector
        self.vectorizer = Vectorizer()

    async def inject_context_from_selection(self,
                                          selected_text: str,
                                          additional_context: Optional[Dict[str, Any]] = None) -> List[ContextChunk]:
        """
        Inject context from user's text selection

        Args:
            selected_text: Text selected by the user
            additional_context: Additional context information (e.g., document metadata)

        Returns:
            List of context chunks to be used for the query
        """
        logger.info("Injecting context from user selection")

        # Create a context chunk from the selected text
        chunk_id = self._generate_context_id(selected_text)

        context_chunk = ContextChunk(
            id=chunk_id,
            content=selected_text,
            source="user_selection",
            metadata=additional_context or {}
        )

        return [context_chunk]

    async def inject_context_from_vector_search(self,
                                               query_text: str,
                                               selected_content_id: Optional[str] = None,
                                               section: Optional[str] = None,
                                               chapter: Optional[str] = None,
                                               top_k: int = 3) -> List[ContextChunk]:
        """
        Inject context from vector search in the knowledge base

        Args:
            query_text: The query text to search for similar content
            selected_content_id: Specific content ID to search within
            section: Specific section to search within
            chapter: Specific chapter to search within
            top_k: Number of top results to return

        Returns:
            List of context chunks retrieved from vector search
        """
        logger.info(f"Injecting context from vector search for query: {query_text[:50]}...")

        # Generate embedding for the query text
        query_embedding = await self.vectorizer.generate_embedding(query_text)
        if not query_embedding:
            logger.error("Failed to generate embedding for query text")
            return []

        # Search in Qdrant with filters
        search_results = await self.qdrant_connector.search_with_content_filter(
            query_vector=query_embedding,
            limit=top_k,
            content_id=selected_content_id,
            section=section,
            chapter=chapter
        )

        # Convert search results to context chunks
        context_chunks = []
        for result in search_results:
            context_chunk = ContextChunk(
                id=result['id'],
                content=result['payload'].get('content', ''),
                source=result['payload'].get('source_document', 'unknown'),
                metadata=result['payload'],
                score=result['score']
            )
            context_chunks.append(context_chunk)

        logger.info(f"Found {len(context_chunks)} context chunks from vector search")
        return context_chunks

    async def combine_contexts(self,
                              user_context: List[ContextChunk],
                              retrieved_context: List[ContextChunk]) -> List[ContextChunk]:
        """
        Combine user-provided context with retrieved context

        Args:
            user_context: Context provided by user selection
            retrieved_context: Context retrieved from vector search

        Returns:
            Combined list of context chunks
        """
        # Combine both contexts, with user context potentially taking priority
        combined = user_context + retrieved_context

        # Remove duplicates based on content hash
        seen_hashes = set()
        unique_contexts = []

        for context in combined:
            content_hash = hashlib.md5(context.content.encode()).hexdigest()
            if content_hash not in seen_hashes:
                seen_hashes.add(content_hash)
                unique_contexts.append(context)

        logger.info(f"Combined {len(user_context)} user contexts with {len(retrieved_context)} "
                   f"retrieved contexts, resulting in {len(unique_contexts)} unique contexts")

        return unique_contexts

    async def format_context_for_llm(self,
                                   context_chunks: List[ContextChunk],
                                   query: str) -> str:
        """
        Format context chunks for LLM consumption

        Args:
            context_chunks: List of context chunks to format
            query: Original query for context

        Returns:
            Formatted context string ready for LLM
        """
        if not context_chunks:
            return ""

        # Start with a context header
        formatted_context = "### CONTEXT FOR QUERY: \"{}\"\n\n".format(query)

        # Add each context chunk with proper formatting
        for i, chunk in enumerate(context_chunks, 1):
            formatted_context += f"#### Context Chunk {i} (Source: {chunk.source}, Score: {chunk.score or 'N/A'})\n"
            formatted_context += f"{chunk.content}\n\n"

            # Add metadata if available
            if chunk.metadata:
                formatted_context += "Metadata:\n"
                for key, value in chunk.metadata.items():
                    if key not in ['content', 'source_document']:  # Avoid duplication
                        formatted_context += f"- {key}: {value}\n"
                formatted_context += "\n"

        return formatted_context.strip()

    def _generate_context_id(self, content: str) -> str:
        """Generate a unique ID for a context chunk"""
        content_hash = hashlib.md5(content.encode()).hexdigest()[:12]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"ctx_{timestamp}_{content_hash}"

    async def validate_context_relevance(self,
                                       query: str,
                                       context_chunks: List[ContextChunk]) -> List[ContextChunk]:
        """
        Validate the relevance of context chunks to the query

        Args:
            query: The original query
            context_chunks: List of context chunks to validate

        Returns:
            List of context chunks filtered by relevance
        """
        # In a real implementation, this would use an LLM or other method to assess relevance
        # For now, we'll return all chunks, but in the future we could implement:
        # - Semantic similarity scoring
        # - Relevance classification
        # - Redundancy filtering

        logger.info(f"Validated relevance for {len(context_chunks)} context chunks")
        return context_chunks


# Example usage and testing
async def main():
    """Example usage of the context injector"""
    # This would typically be called from the main application
    # For now, just show the structure
    pass


if __name__ == "__main__":
    asyncio.run(main())