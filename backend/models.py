"""
models.py

Pydantic models for FastAPI request and response validation.
"""

from typing import Optional, List
from pydantic import BaseModel, Field


# ==========================================================
# Text Chat Request
# ==========================================================

class TextChatRequest(BaseModel):
    text: str = Field(..., min_length=1)
    language: str = Field(default="English")
    voice: str = Field(default="Female")


# ==========================================================
# Text Chat Response
# ==========================================================

class TextChatResponse(BaseModel):
    success: bool
    assistant_text: str
    audio_file: Optional[str] = None
    message: str = ""


# ==========================================================
# Voice Chat Response
# ==========================================================

class VoiceChatResponse(BaseModel):
    success: bool
    user_text: str
    assistant_text: str
    detected_language: str
    language: str
    voice: str
    audio_file: Optional[str] = None
    message: str = ""


# ==========================================================
# Health Check Response
# ==========================================================

class HealthResponse(BaseModel):
    status: str
    application: str
    version: str


# ==========================================================
# History Item
# ==========================================================

class HistoryItem(BaseModel):
    timestamp: str
    user: str
    assistant: str
    language: str
    voice: str


# ==========================================================
# History Response
# ==========================================================

class HistoryResponse(BaseModel):
    history: List[HistoryItem]


# ==========================================================
# Generic Response
# ==========================================================

class APIResponse(BaseModel):
    success: bool
    message: str


# ==========================================================
# Error Response
# ==========================================================

class ErrorResponse(BaseModel):
    success: bool = False
    message: str


# ==========================================================
# TTS Response
# ==========================================================

class TTSResponse(BaseModel):
    success: bool
    audio_file: Optional[str] = None
    voice: str
    message: str


# ==========================================================
# Translation Response
# ==========================================================

class TranslationResponse(BaseModel):
    success: bool
    translated_text: str
    message: str


# ==========================================================
# Whisper Response
# ==========================================================

class WhisperResponse(BaseModel):
    success: bool
    text: str
    language: Optional[str] = None
    confidence: float = 0.0
    message: str = ""


# ==========================================================
# LLM Response
# ==========================================================

class LLMResponse(BaseModel):
    success: bool
    response: str
    message: str = ""