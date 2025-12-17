"""
API Endpoints for RAG Chatbot Functionality

This module defines the FastAPI endpoints for the RAG chatbot system,
including question answering, context injection, and conversation management.
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
import uuid

from src.models.rag_query import RAGQuery, RAGQueryResponse
from src.models.user import User
from src.database.qdrant_connector import QdrantConnector
from src.database.neon_connector import NeonConnector
from src.processing.vectorizer import Vectorizer
from src.rag.context_injector import ContextInjector
from src.rag.retriever import VectorRetriever
from src.rag.chunker import DocumentChunker
from src.ai.gemini_client import GeminiClient
from src.rag.response_formatter import ResponseFormatter
from src.database.database_manager import DatabaseManager
from src.services.rag_service import RAGService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/rag", tags=["rag"])


class QuestionRequest(BaseModel):
    """Request model for asking a question"""
    query: str = Field(..., min_length=1, max_length=2000, description="The question to ask")
    user_id: Optional[str] = Field(None, description="ID of the user asking the question")
    context_selection: Optional[str] = Field(None, description="Selected text to use as context")
    content_id: Optional[str] = Field(None, description="Specific content ID to search within")
    section: Optional[str] = Field(None, description="Specific section to search within")
    chapter: Optional[str] = Field(None, description="Specific chapter to search within")
    top_k: int = Field(5, ge=1, le=20, description="Number of results to retrieve")
    conversation_id: Optional[str] = Field(None, description="ID of the conversation for context")


class QuestionResponse(BaseModel):
    """Response model for question answering"""
    query_id: str
    answer: str
    sources: List[Dict[str, Any]]
    confidence_score: float
    response_time: datetime
    conversation_id: str


class ChatHistoryRequest(BaseModel):
    """Request model for retrieving chat history"""
    user_id: str
    limit: int = Field(20, ge=1, le=100, description="Number of messages to retrieve")
    offset: int = Field(0, ge=0, description="Offset for pagination")


class ChatHistoryResponse(BaseModel):
    """Response model for chat history"""
    messages: List[Dict[str, Any]]
    total_count: int
    has_more: bool


# Global RAG service instance (this would typically be initialized in the main app)
rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """Dependency to get the RAG service instance"""
    if rag_service is None:
        raise HTTPException(status_code=500, detail="RAG service not initialized")
    return rag_service


@router.post("/ask", response_model=QuestionResponse)
async def ask_question(
    request: QuestionRequest,
    rag_service: RAGService = Depends(get_rag_service)
) -> QuestionResponse:
    """
    Ask a question and get an answer from the RAG system.

    This endpoint processes the question through the RAG pipeline:
    1. Retrieves relevant context from the vector database
    2. Optionally injects user-provided context
    3. Uses Gemini to generate an answer based on the context
    4. Formats and validates the response
    5. Saves the query and response to the database
    """
    return await rag_service.process_question(request)


@router.get("/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    user_id: str,
    limit: int = 20,
    offset: int = 0,
    rag_service: RAGService = Depends(get_rag_service)
) -> ChatHistoryResponse:
    """
    Retrieve chat history for a user.

    Returns the user's previous questions and answers with pagination.
    """
    return await rag_service.get_chat_history(user_id, limit, offset)


@router.post("/context-injection")
async def inject_context(
    context_text: str,
    content_metadata: Optional[Dict[str, Any]] = None,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Inject user-selected text as context for future queries.

    This endpoint allows users to select text in the textbook and use it
    as additional context for their questions.
    """
    try:
        context_chunks = await rag_service.context_injector.inject_context_from_selection(
            context_text,
            content_metadata or {}
        )

        return {
            "message": "Context injected successfully",
            "chunk_count": len(context_chunks),
            "chunk_ids": [chunk.id for chunk in context_chunks]
        }
    except Exception as e:
        logger.error(f"Error injecting context: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error injecting context: {str(e)}")


@router.get("/health")
async def rag_health_check():
    """
    Health check for the RAG system.

    Verifies that all components of the RAG system are accessible.
    """
    try:
        # Check Qdrant connection
        vector_count = await rag_service.qdrant_connector.get_all_vectors_count()

        # Check Gemini client (basic check)
        # In a real implementation, you might do a simple test call

        return {
            "status": "healthy",
            "vector_count": vector_count,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"RAG health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail=f"RAG system health check failed: {str(e)}")


@router.get("/search")
async def search_content(
    query: str,
    content_id: Optional[str] = None,
    section: Optional[str] = None,
    chapter: Optional[str] = None,
    top_k: int = 5,
    rag_service: RAGService = Depends(get_rag_service)
):
    """
    Search for content in the textbook using vector similarity.

    This endpoint allows searching for relevant content without generating
    a full answer, useful for content discovery.
    """
    try:
        results = await rag_service.retriever.retrieve_by_vector_search(
            query=query,
            top_k=top_k,
            content_id=content_id,
            section=section,
            chapter=chapter
        )

        formatted_results = []
        for result in results:
            formatted_results.append({
                "id": result.chunk.id,
                "content": result.chunk.text,
                "score": result.score,
                "metadata": result.chunk.metadata,
                "rank": result.rank
            })

        return {
            "query": query,
            "results": formatted_results,
            "count": len(formatted_results)
        }
    except Exception as e:
        logger.error(f"Error searching content: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error searching content: {str(e)}")


# Example usage and testing
async def main():
    """Example usage of the RAG endpoints"""
    # This would typically be called from the main application
    # For now, just show the structure
    pass


if __name__ == "__main__":
    asyncio.run(main())