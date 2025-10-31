"""Pydantic models for request and response validation."""
from pydantic import BaseModel, Field, HttpUrl
from typing import Literal
from datetime import datetime


class UploadRequest(BaseModel):
    """Request model for document upload endpoint."""
    url: HttpUrl = Field(..., description="URL of the document to upload")


class UploadResponse(BaseModel):
    """Response model for document upload endpoint."""
    session_id: str = Field(..., description="Unique session identifier")
    status: str = Field(..., description="Status of the upload (e.g., 'processing', 'completed')")
    message: str = Field(..., description="Descriptive message about the upload")


class ChatMessage(BaseModel):
    """Model representing a single chat message."""
    role: Literal["user", "assistant"] = Field(..., description="Role of the message sender")
    content: str = Field(..., description="Content of the message")


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    session_id: str = Field(..., description="Session identifier")
    query: str = Field(..., description="User query or question")


class SourceDocument(BaseModel):
    """Model representing a source document from retrieval."""
    content: str = Field(..., description="Content of the source document")
    metadata: dict = Field(default_factory=dict, description="Metadata about the source")


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    session_id: str = Field(..., description="Session identifier")
    response: str = Field(..., description="Assistant response")
    sources: list[SourceDocument] = Field(default_factory=list, description="Source documents used")
    message_history: list[ChatMessage] = Field(default_factory=list, description="Chat message history")
    awaiting_feedback: bool = Field(default=False, description="Whether awaiting user feedback on rewritten question")
    rewritten_query: str = Field(default="", description="Rewritten query if awaiting feedback")


class SessionStatusResponse(BaseModel):
    """Response model for session status endpoint."""
    session_id: str = Field(..., description="Session identifier")
    created_at: datetime = Field(..., description="Session creation timestamp")
    last_activity: datetime = Field(..., description="Last activity timestamp")
    message_count: int = Field(..., description="Number of messages in session")
    status: str = Field(..., description="Session status (e.g., 'active', 'expired')")


class ErrorResponse(BaseModel):
    """Standard error response model."""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    status_code: int = Field(..., description="HTTP status code")
