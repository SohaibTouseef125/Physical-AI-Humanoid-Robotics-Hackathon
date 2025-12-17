from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class TextbookContent(BaseModel):
    """
    Represents the educational material on Physical AI and Humanoid Robotics;
    includes chapters, sections, interactive elements, and multimedia content
    """
    id: Optional[str] = None
    title: str
    slug: str  # URL-friendly identifier
    content_type: str  # e.g., "chapter", "section", "lesson", "interactive"
    content: str  # The actual content in Markdown or HTML format
    # Metadata
    author: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    version: Optional[str] = "1.0"
    # Structure
    parent_id: Optional[str] = None  # For hierarchical content (e.g., sections within chapters)
    order: Optional[int] = 0  # Order in which content should be presented
    level: Optional[int] = 0  # Hierarchy level (0 for chapters, 1 for sections, etc.)
    # Educational features
    learning_objectives: Optional[List[str]] = None
    prerequisites: Optional[List[str]] = None
    estimated_reading_time: Optional[int] = None  # in minutes
    difficulty_level: Optional[str] = "intermediate"  # beginner, intermediate, advanced
    # Citations and references
    citations: Optional[List[Dict[str, Any]]] = None  # Formal academic citations
    references: Optional[List[str]] = None
    # Interactive elements
    interactive_elements: Optional[List[Dict[str, Any]]] = None  # Embedded simulations, quizzes, etc.
    multimedia_elements: Optional[List[Dict[str, str]]] = None  # Images, videos, diagrams
    # Search and organization
    tags: Optional[List[str]] = None
    category: Optional[str] = None  # e.g., "Physical AI principles", "embodied intelligence", "humanoid robotics"
    subcategory: Optional[str] = None
    # RAG optimization
    embedding_vector: Optional[List[float]] = None  # For vector search
    chunk_indices: Optional[List[int]] = None  # For document chunking
    # Personalization
    target_backgrounds: Optional[List[str]] = None  # e.g., ["undergraduate", "professional"]
    # Status
    is_published: bool = True
    is_archived: bool = False