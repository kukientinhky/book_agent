"""
Pydantic data models for the Book Education Agent.
"""
from typing import List, Dict, Any, Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from enum import Enum


# =============================================================================
# Enums
# =============================================================================

class SearchType(str, Enum):
    """Search type enumeration."""
    VECTOR = "vector"
    KEYWORD = "keyword"
    HYBRID = "hybrid"


class Genre(str, Enum):
    """Book genre enumeration."""
    FICTION = "fiction"
    NON_FICTION = "non-fiction"
    SCIENCE = "science"
    HISTORY = "history"
    PHILOSOPHY = "philosophy"
    LITERATURE = "literature"
    POETRY = "poetry"
    EDUCATION = "education"
    SELF_HELP = "self-help"
    CHILDREN = "children"
    OTHER = "other"


# =============================================================================
# Book Models
# =============================================================================

class Book(BaseModel):
    """Book data model."""
    id: Optional[int] = None
    title: str = Field(..., description="Book title")
    author: str = Field(..., description="Author name")
    genre: str = Field(..., description="Book genre/category")
    published_year: Optional[int] = Field(None, description="Publication year")
    publisher: Optional[str] = Field(None, description="Publisher name")
    description: str = Field("", description="Book description/summary")
    language: str = Field("Vietnamese", description="Book language")
    pages: Optional[int] = Field(None, description="Number of pages")
    isbn: Optional[str] = Field(None, description="ISBN number")
    rating: Optional[float] = Field(None, ge=0.0, le=5.0, description="Average rating (0-5)")
    price: Optional[float] = Field(None, ge=0.0, description="Price in VND")
    tags: str = Field("", description="Comma-separated tags")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class Author(BaseModel):
    """Author data model."""
    id: Optional[int] = None
    name: str = Field(..., description="Author name")
    bio: str = Field("", description="Author biography")
    nationality: str = Field("Vietnamese", description="Author nationality")
    birth_year: Optional[int] = Field(None, description="Birth year")
    notable_works: str = Field("", description="Notable works (comma-separated)")


# =============================================================================
# Search & Retrieval Models
# =============================================================================

class ChunkResult(BaseModel):
    """Vector search chunk result."""
    chunk_id: str
    book_id: Optional[int] = None
    content: str
    score: float
    metadata: Dict[str, Any] = Field(default_factory=dict)
    source: str = ""

    @field_validator('score')
    @classmethod
    def validate_score(cls, v: float) -> float:
        return max(0.0, min(1.0, v))


class SearchRequest(BaseModel):
    """Search request model."""
    query: str = Field(..., description="Search query", min_length=1, max_length=2000)
    search_type: SearchType = Field(default=SearchType.HYBRID)
    limit: int = Field(default=5, ge=1, le=20)
    genre_filter: Optional[str] = None
    author_filter: Optional[str] = None


class SearchResponse(BaseModel):
    """Search response model."""
    results: List[ChunkResult] = Field(default_factory=list)
    query: str
    search_type: str
    total_results: int = 0


# =============================================================================
# Chat Models
# =============================================================================

class ChatRequest(BaseModel):
    """Chat request model."""
    message: str = Field(..., description="User message", min_length=1, max_length=2000)
    session_id: Optional[str] = Field(None, description="Session ID for conversation continuity")
    user_id: Optional[str] = Field(None, description="User identifier")
    search_type: SearchType = Field(default=SearchType.HYBRID)


class ToolCall(BaseModel):
    """Tool call information."""
    tool_name: str
    args: Dict[str, Any] = Field(default_factory=dict)
    result_summary: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model."""
    message: str
    session_id: str
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    tools_used: List[ToolCall] = Field(default_factory=list)
    guardrail_triggered: bool = False
    guardrail_reason: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ConversationMessage(BaseModel):
    """A single message in conversation history."""
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


# =============================================================================
# Ingestion Models
# =============================================================================

class IngestionConfig(BaseModel):
    """Document ingestion configuration."""
    chunk_size: int = Field(default=500, ge=100, le=2000)
    chunk_overlap: int = Field(default=50, ge=0, le=500)
    file_type: Optional[str] = None


class IngestionResult(BaseModel):
    """Result of document ingestion."""
    filename: str
    chunks_created: int
    books_added: int = 0
    processing_time_ms: float
    errors: List[str] = Field(default_factory=list)


# =============================================================================
# Recommendation Models
# =============================================================================

class RecommendationRequest(BaseModel):
    """Book recommendation request."""
    preferences: str = Field(..., description="User's book preferences description")
    genre: Optional[str] = None
    limit: int = Field(default=3, ge=1, le=10)


class BookRecommendation(BaseModel):
    """A book recommendation."""
    book: Book
    reason: str = ""
    relevance_score: float = 0.0


# =============================================================================
# Health & Error Models
# =============================================================================

class HealthStatus(BaseModel):
    """System health status."""
    status: Literal["healthy", "unhealthy"]
    database: bool
    vector_store: bool
    llm_connection: bool
    version: str = "1.0.0"
    timestamp: datetime = Field(default_factory=datetime.now)


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    error_type: str
    details: Optional[Dict[str, Any]] = None
