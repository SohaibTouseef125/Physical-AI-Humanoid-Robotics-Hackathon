from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class Chunk(BaseModel):
    id: Optional[str] = None
    document_id: str
    content: str
    position: int
    embedding: Optional[List[float]] = None
    metadata: Optional[dict] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class ChunkCreate(BaseModel):
    document_id: str
    content: str
    position: int
    metadata: Optional[dict] = None