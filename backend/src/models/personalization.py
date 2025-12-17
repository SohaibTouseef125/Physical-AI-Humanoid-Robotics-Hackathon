from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class PersonalizationProfile(BaseModel):
    """
    Represents user-specific settings and preferences;
    includes background information, expertise level, language preference, and learning history
    """
    id: Optional[str] = None
    user_id: str  # Reference to the user
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    # Background information
    background: Optional[str] = None  # e.g., "undergraduate student", "early-career professional"
    expertise_level: Optional[str] = None  # e.g., "beginner", "intermediate", "advanced"
    field_of_study: Optional[str] = None  # e.g., "AI", "Robotics", "Engineering"
    professional_role: Optional[str] = None  # e.g., "student", "researcher", "engineer"
    # Learning preferences
    learning_style: Optional[str] = None  # e.g., "visual", "textual", "interactive"
    preferred_pace: Optional[str] = "moderate"  # e.g., "slow", "moderate", "fast"
    preferred_content_format: Optional[List[str]] = None  # e.g., ["text", "video", "interactive"]
    # Content preferences
    preferred_topics: Optional[List[str]] = None  # e.g., ["Physical AI", "Humanoid Robotics"]
    avoid_topics: Optional[List[str]] = None  # Topics user wants to skip
    difficulty_tolerance: Optional[str] = "intermediate"  # Max difficulty level user prefers
    # Language preferences
    preferred_language: str = "en"  # Default language
    secondary_languages: Optional[List[str]] = None  # e.g., ["ur"] for Urdu
    # Learning history and progress
    completed_content: Optional[List[str]] = None  # IDs of completed content
    in_progress_content: Optional[List[str]] = None  # IDs of content in progress
    bookmarked_content: Optional[List[str]] = None  # IDs of bookmarked content
    learning_path: Optional[List[str]] = None  # Ordered list of content IDs for learning path
    # Performance metrics
    content_ratings: Optional[Dict[str, int]] = None  # Content ID to rating (1-5)
    time_spent_per_content: Optional[Dict[str, float]] = None  # Time spent on each content (in minutes)
    completion_rate: Optional[float] = 0.0  # Overall completion percentage
    # Personalization settings
    adaptive_difficulty: bool = True  # Whether to adjust difficulty based on performance
    personalized_recommendations: bool = True  # Whether to receive personalized recommendations
    show_progress_tracking: bool = True  # Whether to show progress indicators
    # Accessibility preferences
    accessibility_needs: Optional[Dict[str, Any]] = None  # e.g., {"high_contrast": True, "larger_text": True}
    # Recommendations
    recommended_content: Optional[List[Dict[str, Any]]] = None  # List of recommended content with reasons
    last_recommended_at: Optional[datetime] = None
    # Goals
    learning_goals: Optional[List[str]] = None  # User's learning objectives
    target_completion_date: Optional[datetime] = None  # When user wants to complete certain content