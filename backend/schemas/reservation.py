"""
Pydantic schemas for reservation-related requests and responses.
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from enum import Enum


class ReservationStatus(str, Enum):
    """Reservation status enumeration."""
    ACTIVE = "active"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


# ==================== REQUEST SCHEMAS ====================

class ReservationCreateRequest(BaseModel):
    """Schema for creating a reservation."""
    book_id: int = Field(..., gt=0)


class ReservationCancelRequest(BaseModel):
    """Schema for cancelling a reservation."""
    reason: Optional[str] = None


class ReservationFulfillRequest(BaseModel):
    """Schema for fulfilling a reservation."""
    copy_id: int = Field(..., gt=0)


# ==================== RESPONSE SCHEMAS ====================

class ReservationResponse(BaseModel):
    """Schema for reservation response."""
    id: int
    user_id: int
    book_id: int
    reservation_date: datetime
    status: str
    expiry_date: Optional[datetime] = None
    notified: bool
    fulfilled_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ReservationDetailResponse(BaseModel):
    """Schema for detailed reservation response with book and user info."""
    id: int
    user_id: int
    user_name: str
    user_email: str
    book_id: int
    book_title: str
    book_isbn: Optional[str] = None
    reservation_date: datetime
    status: str
    expiry_date: Optional[datetime] = None
    notified: bool
    fulfilled_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    # Computed field
    queue_position: Optional[int] = None
    
    model_config = ConfigDict(from_attributes=True)


class ReservationListResponse(BaseModel):
    """Schema for paginated reservation list."""
    reservations: list[ReservationDetailResponse]
    total: int
    page: int
    page_size: int
