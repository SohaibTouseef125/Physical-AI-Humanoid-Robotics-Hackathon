from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TextSelection(BaseModel):
    id: Optional[str] = None
    session_id: Optional[str] = None
    selected_text: str
    context_url: Optional[str] = None
    question: Optional[str] = None
    created_at: Optional[datetime] = None
    metadata: Optional[dict] = None

class TextSelectionCreate(BaseModel):
    session_id: Optional[str] = None
    selected_text: str
    context_url: Optional[str] = None
    question: Optional[str] = None
    metadata: Optional[dict] = None