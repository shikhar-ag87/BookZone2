"""
Pydantic schemas for analytics and system-related requests and responses.
"""
from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime


# ==================== ANALYTICS SCHEMAS ====================

class TrendingBookResponse(BaseModel):
    """Schema for trending book response."""
    book_id: int
    title: str
    isbn: Optional[str] = None
    cover_image_url: Optional[str] = None
    authors: List[str] = []
    genres: List[str] = []
    borrow_count: int
    popularity_score: float
    
    model_config = ConfigDict(from_attributes=True)


class RecommendedBookResponse(BaseModel):
    """Schema for recommended book response."""
    book_id: int
    title: str
    isbn: Optional[str] = None
    cover_image_url: Optional[str] = None
    authors: List[str] = []
    genres: List[str] = []
    recommendation_score: float
    reason: str  # Why this book is recommended
    
    model_config = ConfigDict(from_attributes=True)


class DashboardStatsResponse(BaseModel):
    """Schema for dashboard statistics."""
    # Member stats
    active_loans: Optional[int] = None
    overdue_loans: Optional[int] = None
    total_borrowed: Optional[int] = None
    unpaid_fines: Optional[float] = None
    active_reservations: Optional[int] = None
    
    # Librarian/Admin stats
    total_books: Optional[int] = None
    total_copies: Optional[int] = None
    available_copies: Optional[int] = None
    total_members: Optional[int] = None
    active_members: Optional[int] = None
    total_loans_today: Optional[int] = None
    total_returns_today: Optional[int] = None
    overdue_items: Optional[int] = None
    pending_reservations: Optional[int] = None
    total_fines_collected: Optional[float] = None


class GenrePreferenceRequest(BaseModel):
    """Schema for setting genre preferences."""
    genre_id: int
    preference_score: int = 5  # 1-10 scale


class UserActivityResponse(BaseModel):
    """Schema for user activity log."""
    activity_type: str  # "checkout", "return", "reservation", etc.
    book_title: str
    timestamp: datetime
    details: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


# ==================== SYSTEM SETTINGS SCHEMAS ====================

class SystemSettingResponse(BaseModel):
    """Schema for system setting response."""
    key: str
    value: str
    description: Optional[str] = None
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class SystemSettingUpdateRequest(BaseModel):
    """Schema for updating system setting."""
    value: str
