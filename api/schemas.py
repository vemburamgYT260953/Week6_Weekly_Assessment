
from pydantic import BaseModel, Field
from typing import Optional


class SearchRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        description="Semantic search query"
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )

    doc_type: Optional[str] = None

    min_score: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0
    )


class SearchResult(BaseModel):
    source: str
    page: Optional[int] = None
    section: Optional[str] = None
    score: float
    text: str


class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[SearchResult]


class DocumentUploadResponse(BaseModel):
    filename: str
    chunks_indexed: int
    collection: str
    total_points: int


class HealthResponse(BaseModel):
    status: str
    collection: str
    total_points: int
