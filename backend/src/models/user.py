from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class User(BaseModel):
    """
    Represents students and professionals accessing the textbook;
    includes authentication credentials, background information, preferences, and learning progress
    """
    id: Optional[str] = None
    email: str
    username: Optional[str] = None
    full_name: Optional[str] = None
    hashed_password: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    # Background information
    background: Optional[str] = None  # e.g., "undergraduate student", "early-career professional", "researcher"
    expertise_level: Optional[str] = None  # e.g., "beginner", "intermediate", "advanced"
    # Preferences
    preferred_language: str = "en"  # Default to English, can be "ur" for Urdu, etc.
    accessibility_preferences: Optional[dict] = None
    # Learning progress
    progress_tracking: Optional[dict] = None  # Track progress through textbook content
    learning_paths: Optional[list] = None  # Personalized learning paths
    last_accessed_content: Optional[str] = None
    last_accessed_at: Optional[datetime] = None