from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import logging
from contextlib import asynccontextmanager
from src.api.query import router as query_router
from src.api.health import router as health_router
from src.api.content import router as content_router
from src.api.user import router as user_router
from src.api.translation import router as translation_router
from src.api.rag_endpoints import router as rag_router

from middleware.logging import LoggingMiddleware
from middleware.rate_limit import rate_limit_middleware
from middleware.error_handler import (
    global_exception_handler,
    validation_exception_handler,
    http_exception_handler
)
from services.config_service import config_service
from database.database_manager import get_db, DatabaseManager
from services.rag_service import RAGService
from ai.gemini_client import GeminiClient
from rag.response_formatter import ResponseFormatter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting RAG Chatbot API")
    # Validate configuration on startup
    try:
        config_service  # This will trigger validation
        logger.info("Configuration validated successfully")

        # Initialize database connections
        db_manager = DatabaseManager()
        await db_manager.initialize()
        app.state.db_manager = db_manager
        logger.info("Database connections initialized successfully")

        # Initialize RAG service components
        from api.rag_endpoints import rag_service
        gemini_client = GeminiClient()
        response_formatter = ResponseFormatter()

        # Create and store RAG service
        app.state.rag_service = RAGService(
            qdrant_connector=db_manager.qdrant_connector,
            neon_connector=db_manager.neon_connector,
            gemini_client=gemini_client,
            response_formatter=response_formatter
        )

        # Update the global rag_service variable in the rag_endpoints module
        import api.rag_endpoints
        api.rag_endpoints.rag_service = app.state.rag_service

        logger.info("RAG service initialized successfully")
    except Exception as e:
        logger.error(f"Startup failed: {str(e)}")
        raise
    yield
    # Shutdown
    if hasattr(app.state, 'db_manager'):
        await app.state.db_manager.close()
    logger.info("Shutting down RAG Chatbot API")

app = FastAPI(
    title="RAG Chatbot API",
    description="API for the RAG chatbot to answer questions about book content",
    version="1.0.0",
    lifespan=lifespan
)

# Add custom logging middleware
app.add_middleware(LoggingMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add exception handlers
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)

# Include routers
app.include_router(health_router, prefix="/health", tags=["health"])
app.include_router(query_router, prefix="/api", tags=["query"])
app.include_router(content_router, prefix="/api/content", tags=["content"])
app.include_router(user_router, prefix="/api/user", tags=["user"])
app.include_router(translation_router, prefix="/api/translation", tags=["translation"])
app.include_router(rag_router, prefix="/api", tags=["rag"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)