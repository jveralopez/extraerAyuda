# pyright: reportMissingImports=false
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: str
    content: str


class QueryRequest(BaseModel):
    question: str = Field(min_length=5)
    version: str | None = None
    module: str | None = None
    selectedChoice: dict[str, str] | None = None
    history: list[ChatMessage] = Field(default_factory=list)
    topK: int = Field(default=12, ge=1, le=20)


class SourceItem(BaseModel):
    path: str
    version: str
    module: str
    process: str
    section: str
    score: float | int


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceItem]
    used_chunks: int
    warnings: list[str] = Field(default_factory=list)
