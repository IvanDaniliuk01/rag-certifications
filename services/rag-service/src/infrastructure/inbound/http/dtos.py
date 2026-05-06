from typing import Literal

from pydantic import BaseModel, Field


class MessageDTO(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    history: list[MessageDTO] = Field(default_factory=list)


class CitationDTO(BaseModel):
    page_number: int
    snippet: str
    score: float
    source: str


class AskResponse(BaseModel):
    answer: str
    sources: list[CitationDTO]


class HealthResponse(BaseModel):
    status: str
    collection: str
    model: str
