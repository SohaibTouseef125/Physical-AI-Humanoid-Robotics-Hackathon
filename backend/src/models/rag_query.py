from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class RAGQuery(BaseModel):
    """
    Represents user questions submitted to the chatbot;
    includes the question text, context, and the AI-generated response
    """
    id: Optional[str] = None
    user_id: Optional[str] = None  # ID of the user who made the query
    query_text: str  # The original question asked by the user
    query_timestamp: Optional[datetime] = None
    # Context information
    selected_text: Optional[str] = None  # Text selected by user for context injection
    context_sources: Optional[List[str]] = None  # IDs or references to content used for context
    context_metadata: Optional[Dict[str, Any]] = None  # Additional context information
    # RAG processing
    retrieved_chunks: Optional[List[Dict[str, Any]]] = None  # Retrieved content chunks
    similarity_scores: Optional[List[float]] = None  # Similarity scores for retrieved chunks
    # AI response
    response_text: Optional[str] = None  # The AI-generated response
    response_timestamp: Optional[datetime] = None
    response_metadata: Optional[Dict[str, Any]] = None  # Additional response metadata
    # Quality and validation
    response_confidence: Optional[float] = None  # Confidence score for the response
    grounded_in_context: bool = False  # Whether the response is grounded in the provided context
    # User interaction
    user_feedback: Optional[str] = None  # User feedback on response quality
    feedback_score: Optional[int] = None  # Numeric feedback score (e.g., 1-5)
    feedback_timestamp: Optional[datetime] = None
    # Technical details
    processing_time: Optional[float] = None  # Time taken to process the query (in seconds)
    model_used: Optional[str] = "gemini-pro"  # Which AI model was used
    parameters: Optional[Dict[str, Any]] = None  # Parameters used for the query
    # Status and tracking
    status: str = "processed"  # Status: "processing", "processed", "error"
    error_message: Optional[str] = None  # Error message if status is "error"
    # Personalization
    user_background_context: Optional[Dict[str, Any]] = None  # User background for personalized response
    # Language
    query_language: str = "en"  # Language of the query
    response_language: str = "en"  # Language of the response


class RAGQueryResponse(BaseModel):
    """
    Represents the response from the RAG system to a query;
    includes the AI-generated answer, sources, and metadata
    """
    query: str  # The original query
    response: str  # The AI-generated response
    context_used: str  # Context that was used to generate the response
    sources: List[Dict[str, Any]]  # Sources referenced in the response
    confidence_score: float  # Confidence score for the response (0.0 to 1.0)
    response_time: datetime  # Time when the response was generated
    query_id: str  # ID of the query
    user_id: Optional[str] = None  # ID of the user who made the query