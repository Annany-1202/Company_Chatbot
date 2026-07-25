"""
Pydantic models for request/response schemas.
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ─── Chat ─────────────────────────────────────────────
class ChatRequest(BaseModel):
    conversation_id: int
    message: str


class SourceCitation(BaseModel):
    document_name: str
    page_number: Optional[int] = None
    section_title: Optional[str] = None
    chunk_text: str
    score: float
    image_path: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[SourceCitation] = []
    image_paths: List[str] = []
    conversation_id: int


# ─── Conversations ────────────────────────────────────
class ConversationCreate(BaseModel):
    title: Optional[str] = "New Conversation"


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    sources: str  # JSON string
    image_paths: str  # JSON string
    timestamp: datetime

    class Config:
        from_attributes = True


# ─── Documents ────────────────────────────────────────
class DocumentUploadResponse(BaseModel):
    message: str
    filename: str
    status: str


class DocumentApproveRequest(BaseModel):
    document_id: int


class DocumentOut(BaseModel):
    id: int
    filename: str
    filepath: str
    source: str
    status: str
    approved: bool
    created_at: datetime
    ingested_at: Optional[datetime] = None
    chunk_count: int

    class Config:
        from_attributes = True


# ─── Website ─────────────────────────────────────────
class WebsiteScrapeRequest(BaseModel):
    url: str
    max_pages: Optional[int] = 10


class WebsiteScrapeResponse(BaseModel):
    message: str
    pages_scraped: int
    chunks_created: int


# ─── Analytics ────────────────────────────────────────
class AnalyticsResponse(BaseModel):
    query_count: int
    top_queries: List[dict]
    top_documents: List[dict]
    average_response_time: float


# ─── Embeddings ──────────────────────────────────────
class GenerateEmbeddingsRequest(BaseModel):
    filepath: Optional[str] = None  # if None, re-embed all


class GenerateEmbeddingsResponse(BaseModel):
    message: str
    chunks_processed: int
