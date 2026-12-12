from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class MessageIn(BaseModel):
    text: str = Field(min_length=1, max_length=50_000)
    language: Literal["en", "hi", "te", "ur"] = "en"
    source_type: Literal["message", "screenshot", "voice"] = "message"


class UrlIn(BaseModel):
    url: str = Field(min_length=1, max_length=4096)
    language: Literal["en", "hi", "te", "ur"] = "en"


class AssistantIn(BaseModel):
    question: str = Field(default="", max_length=600)
    language: Literal["en", "hi", "te", "ur"] = "en"
    analysis_id: str | None = Field(default=None, max_length=64)
