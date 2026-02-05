"""Pydantic schemas, clear and strict they are.

All requests and responses structured, they must be.
"""
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., description="User question")
    session_id: str | None = Field(None, description="Optional session id")


class ChatChunk(BaseModel):
    text: str
    done: bool = False


class PDFUploadResponse(BaseModel):
    filename: str
    pages: int
    text_length: int


class ErrorResponse(BaseModel):
    detail: str
