from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class Translation(BaseModel):
    """
    Represents content in different languages;
    includes English source content and Urdu translations
    """
    id: Optional[str] = None
    source_content_id: str  # ID of the original content
    source_language: str = "en"  # Source language code (default: English)
    target_language: str  # Target language code (e.g., "ur" for Urdu)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    # Translation content
    source_text: str  # Original text in source language
    translated_text: str  # Translated text in target language
    # Translation metadata
    translator: Optional[str] = "gemini"  # Method used for translation (e.g., "gemini", "human", "other")
    translation_quality_score: Optional[float] = None  # Quality score if available
    is_reviewed: bool = False  # Whether the translation has been reviewed by a human
    reviewer: Optional[str] = None  # ID or name of the reviewer
    reviewed_at: Optional[datetime] = None
    # Content type information
    content_type: Optional[str] = None  # e.g., "textbook_content", "rag_response", "ui_element"
    content_section: Optional[str] = None  # e.g., "title", "body", "caption"
    # Technical details
    model_used: Optional[str] = "gemini-pro"  # Which AI model was used for translation
    parameters: Optional[Dict[str, Any]] = None  # Parameters used for the translation
    processing_time: Optional[float] = None  # Time taken to translate (in seconds)
    # Status and validation
    status: str = "completed"  # Status: "pending", "in_progress", "completed", "error"
    error_message: Optional[str] = None  # Error message if status is "error"
    # Accuracy and validation
    technical_accuracy: Optional[float] = None  # Accuracy score for technical terminology
    cultural_suitability: Optional[float] = None  # Suitability for target culture
    context_preserved: bool = True  # Whether context was preserved in translation
    # Caching information
    cache_expiration: Optional[datetime] = None  # When this translation should be refreshed
    # Usage tracking
    times_used: int = 0  # Number of times this translation has been served
    last_used_at: Optional[datetime] = None
    # Quality metrics
    source_complexity: Optional[str] = None  # Complexity level of source text
    translation_difficulty: Optional[str] = None  # Difficulty level of translation
    confidence_score: Optional[float] = None  # Confidence in translation quality