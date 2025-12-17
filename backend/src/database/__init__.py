"""
Database connection module for the Physical AI & Humanoid Robotics Textbook RAG Chatbot
Handles connections to both Neon Postgres and Qdrant vector database
"""
from .database_manager import DatabaseManager, get_db, get_vector_db
from .neon_connector import NeonConnector
from .qdrant_connector import QdrantConnector

__all__ = [
    "DatabaseManager",
    "NeonConnector",
    "QdrantConnector",
    "get_db",
    "get_vector_db"
]