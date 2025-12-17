"""
Retrieval Mechanism for RAG System

This module implements vector similarity-based retrieval for the RAG system,
finding the most relevant content chunks based on semantic similarity to the query.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import numpy as np
from scipy.spatial.distance import cosine
import heapq

from src.database.qdrant_connector import QdrantConnector
from src.processing.vectorizer import Vectorizer
from .chunker import TextChunk

logger = logging.getLogger(__name__)


@dataclass
class RetrievalResult:
    """Represents a retrieval result with content and relevance score"""
    chunk: TextChunk
    score: float  # Similarity score (higher is better)
    rank: int  # Rank in the retrieval results


class VectorRetriever:
    """Handles vector-based retrieval for RAG system"""

    def __init__(self, qdrant_connector: QdrantConnector, vectorizer: Vectorizer = None):
        self.qdrant_connector = qdrant_connector
        self.vectorizer = vectorizer or Vectorizer()
        self.default_top_k = 5
        self.similarity_threshold = 0.3  # Minimum similarity score to consider

    async def retrieve_by_vector_search(self,
                                      query: str,
                                      top_k: int = None,
                                      filters: Optional[Dict[str, Any]] = None,
                                      content_id: Optional[str] = None,
                                      section: Optional[str] = None,
                                      chapter: Optional[str] = None) -> List[RetrievalResult]:
        """
        Retrieve relevant chunks using vector similarity search

        Args:
            query: Query text to search for
            top_k: Number of top results to return
            filters: Additional filters to apply
            content_id: Specific content ID to search within
            section: Specific section to search within
            chapter: Specific chapter to search within

        Returns:
            List of retrieval results sorted by relevance
        """
        if top_k is None:
            top_k = self.default_top_k

        logger.info(f"Performing vector retrieval for query: {query[:100]}...")

        # Generate embedding for the query
        query_embedding = await self.vectorizer.generate_embedding(query)
        if not query_embedding:
            logger.error("Failed to generate embedding for query")
            return []

        # Search in Qdrant
        search_results = await self.qdrant_connector.search_with_content_filter(
            query_vector=query_embedding,
            limit=top_k,
            content_id=content_id,
            section=section,
            chapter=chapter
        )

        # Convert search results to RetrievalResult objects
        retrieval_results = []
        for i, result in enumerate(search_results):
            # Create a TextChunk from the search result
            chunk = TextChunk(
                id=result['id'],
                text=result['payload'].get('content', ''),
                start_pos=result['payload'].get('start_idx', 0),
                end_pos=result['payload'].get('end_idx', 0),
                metadata=result['payload'],
                score=result['score']  # Qdrant score
            )

            retrieval_result = RetrievalResult(
                chunk=chunk,
                score=result['score'],
                rank=i + 1
            )

            retrieval_results.append(retrieval_result)

        logger.info(f"Retrieved {len(retrieval_results)} results from vector search")
        return retrieval_results

    async def retrieve_by_embedding_similarity(self,
                                            query_embedding: List[float],
                                            text_chunks: List[TextChunk],
                                            top_k: int = None) -> List[RetrievalResult]:
        """
        Retrieve relevant chunks by computing similarity with provided embedding

        Args:
            query_embedding: Pre-computed embedding for the query
            text_chunks: List of text chunks to search through
            top_k: Number of top results to return

        Returns:
            List of retrieval results sorted by similarity
        """
        if top_k is None:
            top_k = self.default_top_k

        if not query_embedding:
            logger.error("Query embedding is empty")
            return []

        # Calculate similarity scores for each chunk
        similarities = []
        for i, chunk in enumerate(text_chunks):
            if chunk.embedding is None:
                # If chunk doesn't have embedding, skip it
                continue

            # Calculate cosine similarity
            similarity = 1 - cosine(query_embedding, chunk.embedding)
            similarities.append((i, similarity))

        # Sort by similarity (highest first) and get top-k
        similarities.sort(key=lambda x: x[1], reverse=True)
        top_similarities = similarities[:top_k]

        # Create retrieval results
        retrieval_results = []
        for rank, (chunk_idx, similarity) in enumerate(top_similarities, 1):
            retrieval_result = RetrievalResult(
                chunk=text_chunks[chunk_idx],
                score=similarity,
                rank=rank
            )
            retrieval_results.append(retrieval_result)

        logger.info(f"Computed embedding similarity for {len(text_chunks)} chunks, "
                   f"returned {len(retrieval_results)} top results")
        return retrieval_results

    async def hybrid_retrieval(self,
                             query: str,
                             keyword_weight: float = 0.3,
                             vector_weight: float = 0.7,
                             top_k: int = None,
                             filters: Optional[Dict[str, Any]] = None) -> List[RetrievalResult]:
        """
        Perform hybrid retrieval combining keyword and vector search

        Args:
            query: Query text
            keyword_weight: Weight for keyword-based results
            vector_weight: Weight for vector-based results
            top_k: Number of top results to return
            filters: Additional filters to apply

        Returns:
            List of retrieval results with combined scores
        """
        if top_k is None:
            top_k = self.default_top_k

        logger.info(f"Performing hybrid retrieval for query: {query[:100]}...")

        # Get vector-based results
        vector_results = await self.retrieve_by_vector_search(query, top_k * 2, filters)

        # For a full hybrid approach, we would also need keyword search results
        # For now, we'll just return the vector results as they are more relevant for RAG
        # In a production system, we would combine with keyword search (e.g., using BM25)

        # Normalize scores to [0, 1] range for proper combination
        if vector_results:
            max_score = max(result.score for result in vector_results)
            if max_score > 0:
                for result in vector_results:
                    result.score = result.score / max_score  # Normalize to [0, 1]

        # Since we don't have keyword search implemented, return just vector results
        # In a full implementation, we would combine both scores
        final_results = vector_results[:top_k]

        logger.info(f"Hybrid retrieval returned {len(final_results)} results")
        return final_results

    async def retrieve_with_reranking(self,
                                    query: str,
                                    top_k: int = None,
                                    rerank_k: int = 10) -> List[RetrievalResult]:
        """
        Retrieve results and rerank them for better relevance

        Args:
            query: Query text
            top_k: Number of results to initially retrieve
            rerank_k: Number of results to rerank (should be >= top_k)

        Returns:
            List of reranked retrieval results
        """
        if top_k is None:
            top_k = self.default_top_k

        # First, retrieve more results than needed for reranking
        initial_results = await self.retrieve_by_vector_search(query, rerank_k)

        # Rerank based on multiple factors
        reranked_results = self._rerank_results(query, initial_results)

        # Return top-k results
        final_results = reranked_results[:top_k]

        logger.info(f"Reranked retrieval returned {len(final_results)} results")
        return final_results

    def _rerank_results(self, query: str, results: List[RetrievalResult]) -> List[RetrievalResult]:
        """Rerank results based on multiple relevance factors"""
        reranked = []

        for result in results:
            # Calculate additional relevance factors
            content_relevance = self._calculate_content_relevance(query, result.chunk.text)
            metadata_relevance = self._calculate_metadata_relevance(query, result.chunk.metadata)

            # Combine scores (this is a simplified version)
            combined_score = (
                0.6 * result.score +  # Original vector similarity
                0.3 * content_relevance +  # Content relevance
                0.1 * metadata_relevance  # Metadata relevance
            )

            reranked_result = RetrievalResult(
                chunk=result.chunk,
                score=combined_score,
                rank=result.rank  # Will be updated after sorting
            )
            reranked.append(reranked_result)

        # Sort by combined score and update ranks
        reranked.sort(key=lambda x: x.score, reverse=True)
        for i, result in enumerate(reranked):
            result.rank = i + 1

        return reranked

    def _calculate_content_relevance(self, query: str, content: str) -> float:
        """Calculate content-based relevance score"""
        query_words = set(query.lower().split())
        content_words = set(content.lower().split())

        if not query_words:
            return 0.0

        # Calculate Jaccard similarity between query and content
        intersection = len(query_words.intersection(content_words))
        union = len(query_words.union(content_words))

        if union == 0:
            return 0.0

        jaccard_similarity = intersection / union

        # Also consider term frequency
        query_in_content_count = sum(1 for word in query_words if word in content_words)
        term_match_ratio = query_in_content_count / len(query_words)

        # Combine both measures
        return (jaccard_similarity * 0.7 + term_match_ratio * 0.3)

    def _calculate_metadata_relevance(self, query: str, metadata: Dict[str, Any]) -> float:
        """Calculate metadata-based relevance score"""
        relevance_score = 0.0
        max_possible_score = 0.0

        # Check for matches in important metadata fields
        important_fields = ['title', 'section', 'chapter', 'tags', 'category']

        query_lower = query.lower()
        for field in important_fields:
            max_possible_score += 1.0  # Each field can contribute up to 1.0
            if field in metadata:
                field_value = str(metadata[field]).lower()
                if query_lower in field_value:
                    relevance_score += 1.0
                elif any(word in field_value for word in query_lower.split()):
                    relevance_score += 0.5  # Partial match

        # Normalize to [0, 1] range
        if max_possible_score > 0:
            relevance_score = relevance_score / max_possible_score

        return relevance_score

    async def filter_by_relevance_threshold(self,
                                          results: List[RetrievalResult],
                                          threshold: float = None) -> List[RetrievalResult]:
        """
        Filter results by relevance threshold

        Args:
            results: List of retrieval results
            threshold: Minimum relevance score to keep (if None, uses default)

        Returns:
            Filtered list of retrieval results
        """
        if threshold is None:
            threshold = self.similarity_threshold

        filtered_results = [result for result in results if result.score >= threshold]

        logger.info(f"Filtered {len(results)} results to {len(filtered_results)} "
                   f"based on threshold {threshold}")

        return filtered_results

    async def retrieve_and_format_context(self,
                                        query: str,
                                        top_k: int = None,
                                        context_window_size: int = 2048) -> str:
        """
        Retrieve relevant chunks and format them as context for LLM

        Args:
            query: Query text
            top_k: Number of results to retrieve
            context_window_size: Maximum size of context window in tokens/characters

        Returns:
            Formatted context string
        """
        if top_k is None:
            top_k = self.default_top_k

        results = await self.retrieve_with_reranking(query, top_k)

        # Filter by relevance
        results = await self.filter_by_relevance_threshold(results)

        # Format as context
        context_parts = [f"Context for query: '{query}'\n"]
        current_size = len(context_parts[0])

        for result in results:
            chunk_text = f"\n--- Source: {result.chunk.metadata.get('title', 'Unknown')} ---\n"
            chunk_text += f"Relevance Score: {result.score:.3f}\n"
            chunk_text += result.chunk.text
            chunk_text += "\n"

            # Check if adding this chunk would exceed context window
            if current_size + len(chunk_text) > context_window_size and context_parts != [""]:
                logger.info(f"Stopping context formation at {current_size} chars due to window size limit")
                break

            context_parts.append(chunk_text)
            current_size += len(chunk_text)

        formatted_context = "".join(context_parts)
        logger.info(f"Formatted context with {len(results)} chunks, total size: {len(formatted_context)} chars")

        return formatted_context


# Example usage and testing
async def main():
    """Example usage of the vector retriever"""
    # This would typically be called from the main application
    # For now, just show the structure
    pass


if __name__ == "__main__":
    asyncio.run(main())