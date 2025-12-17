from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import logging

from src.services.rag_service import RAGService
from src.services.gemini_service import GeminiService
from src.services.qdrant_service import QdrantService
from src.services.neon_service import NeonService

router = APIRouter()

# Request model
class QueryRequest(BaseModel):
    question: str
    selected_text: Optional[str] = None

# Response model
class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    used_selected_text: bool
    confidence_score: float

# Initialize services
gemini_service = GeminiService()
qdrant_service = QdrantService()
neon_service = NeonService()
rag_service = RAGService(
    gemini_service=gemini_service,
    qdrant_service=qdrant_service,
    neon_service=neon_service
)

@router.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """
    Query endpoint that handles both general questions and selected-text questions.

    When selected_text is provided:
    - Only uses the selected text as source (bypasses vector retrieval)
    - Returns answer based solely on the provided text

    When selected_text is not provided:
    - Performs vector search in Qdrant
    - Uses retrieved documents to generate answer
    """
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")

        # If selected text is provided and not too short, use it directly
        if request.selected_text and len(request.selected_text.strip()) >= 200:
            # Use only the selected text as source - bypass retrieval
            answer, confidence = await rag_service.generate_from_selected_text(
                question=request.question,
                selected_text=request.selected_text
            )

            return QueryResponse(
                answer=answer,
                sources=["selected_text"],
                used_selected_text=True,
                confidence_score=confidence
            )
        elif request.selected_text and len(request.selected_text.strip()) > 0 and len(request.selected_text.strip()) < 200:
            # Selected text is too short, suggest expansion or use with consent
            # For now, we'll return a suggestion to the user
            return QueryResponse(
                answer="Selected text is too short. Please select more text or use general search.",
                sources=[],
                used_selected_text=False,
                confidence_score=0.0
            )
        else:
            # Perform normal RAG query using vector search
            answer, sources, confidence = await rag_service.generate_from_retrieval(
                question=request.question
            )

            return QueryResponse(
                answer=answer,
                sources=sources,
                used_selected_text=False,
                confidence_score=confidence
            )

    except Exception as e:
        logging.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")