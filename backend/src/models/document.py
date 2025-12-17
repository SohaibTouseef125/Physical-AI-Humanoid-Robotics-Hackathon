from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Document(BaseModel):
    id: Optional[str] = None
    source_url: str
    content_hash: str
    title: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    metadata: Optional[dict] = None

class DocumentCreate(BaseModel):
    source_url: str
    content_hash: str
    title: Optional[str] = None
    metadata: Optional[dict] = None