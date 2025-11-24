from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    """Response model for document upload"""
    document_id: str
    filename: str
    message: str
    chunks_created: int


class QueryRequest(BaseModel):
    """Request model for RAG query"""
    question: str = Field(..., min_length=1, description="The question to ask")
    top_k: Optional[int] = Field(5, description="Number of chunks to retrieve")


class RetrievedChunk(BaseModel):
    """Model for a retrieved chunk"""
    text: str
    score: float
    document_id: str
    chunk_id: int
    metadata: dict = {}


class QueryResponse(BaseModel):
    """Response model for RAG query"""
    question: str
    answer: str
    retrieved_chunks: List[RetrievedChunk]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DocumentInfo(BaseModel):
    """Model for document information"""
    document_id: str
    filename: str
    chunk_count: int
    upload_date: datetime


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    qdrant_status: str
    redis_status: str
