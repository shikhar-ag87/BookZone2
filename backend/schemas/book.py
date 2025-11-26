"""
Pydantic schemas for book-related requests and responses.
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum


class CopyCondition(str, Enum):
    """Book copy condition enumeration."""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    DAMAGED = "damaged"


class CopyStatus(str, Enum):
    """Book copy status enumeration."""
    AVAILABLE = "available"
    BORROWED = "borrowed"
    RESERVED = "reserved"
    MAINTENANCE = "maintenance"
    LOST = "lost"


# ==================== REQUEST SCHEMAS ====================

class GenreCreate(BaseModel):
    """Schema for creating a genre."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None


class AuthorCreate(BaseModel):
    """Schema for creating an author."""
    name: str = Field(..., min_length=1, max_length=255)
    biography: Optional[str] = None
    birth_year: Optional[int] = Field(None, ge=1000, le=2100)
    country: Optional[str] = Field(None, max_length=100)


class BookCreateRequest(BaseModel):
    """Schema for creating a book."""
    isbn: Optional[str] = Field(None, max_length=20)
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    publisher: Optional[str] = Field(None, max_length=255)
    publication_year: Optional[int] = Field(None, ge=1000, le=2100)
    language: str = Field(default="English", max_length=50)
    page_count: Optional[int] = Field(None, gt=0)
    cover_image_url: Optional[str] = None
    author_ids: List[int] = Field(default_factory=list)
    genre_ids: List[int] = Field(default_factory=list)


class BookUpdateRequest(BaseModel):
    """Schema for updating a book."""
    isbn: Optional[str] = Field(None, max_length=20)
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = None
    publisher: Optional[str] = Field(None, max_length=255)
    publication_year: Optional[int] = Field(None, ge=1000, le=2100)
    language: Optional[str] = Field(None, max_length=50)
    page_count: Optional[int] = Field(None, gt=0)
    cover_image_url: Optional[str] = None
    author_ids: Optional[List[int]] = None
    genre_ids: Optional[List[int]] = None


class BookSearchRequest(BaseModel):
    """Schema for advanced book search."""
    query: Optional[str] = None  # Fuzzy search on title/author
    title: Optional[str] = None
    author: Optional[str] = None
    genre_ids: Optional[List[int]] = None
    isbn: Optional[str] = None
    publisher: Optional[str] = None
    publication_year: Optional[int] = None
    language: Optional[str] = None
    min_year: Optional[int] = None
    max_year: Optional[int] = None


class BookCopyCreateRequest(BaseModel):
    """Schema for creating a book copy."""
    copy_number: str = Field(..., max_length=50)
    condition: CopyCondition = CopyCondition.GOOD
    location: Optional[str] = Field(None, max_length=100)


class BookCopyUpdateRequest(BaseModel):
    """Schema for updating a book copy."""
    condition: Optional[CopyCondition] = None
    status: Optional[CopyStatus] = None
    location: Optional[str] = Field(None, max_length=100)


# ==================== RESPONSE SCHEMAS ====================

class GenreResponse(BaseModel):
    """Schema for genre response."""
    id: int
    name: str
    description: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class AuthorResponse(BaseModel):
    """Schema for author response."""
    id: int
    name: str
    biography: Optional[str] = None
    birth_year: Optional[int] = None
    country: Optional[str] = None
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class BookCopyResponse(BaseModel):
    """Schema for book copy response."""
    id: int
    book_id: int
    copy_number: str
    condition: str
    status: str
    location: Optional[str] = None
    acquisition_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class BookResponse(BaseModel):
    """Schema for basic book response."""
    id: int
    isbn: Optional[str] = None
    title: str
    description: Optional[str] = None
    publisher: Optional[str] = None
    publication_year: Optional[int] = None
    language: str
    page_count: Optional[int] = None
    cover_image_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class BookDetailResponse(BaseModel):
    """Schema for detailed book response with authors, genres, and copies."""
    id: int
    isbn: Optional[str] = None
    title: str
    description: Optional[str] = None
    publisher: Optional[str] = None
    publication_year: Optional[int] = None
    language: str
    page_count: Optional[int] = None
    cover_image_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    authors: List[AuthorResponse] = []
    genres: List[GenreResponse] = []
    copies: List[BookCopyResponse] = []
    available_copies_count: int = 0
    total_copies_count: int = 0
    
    model_config = ConfigDict(from_attributes=True)


class BookListResponse(BaseModel):
    """Schema for paginated book list."""
    books: List[BookResponse]
    total: int
    page: int
    page_size: int


class BookSearchResult(BaseModel):
    """Schema for book search result with relevance score."""
    book: BookDetailResponse
    relevance_score: float = Field(..., ge=0, le=100)
