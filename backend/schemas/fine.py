"""
Pydantic schemas for fine-related requests and responses.
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, date
from decimal import Decimal
from enum import Enum


class FineStatus(str, Enum):
    """Fine status enumeration."""
    UNPAID = "unpaid"
    PAID = "paid"
    WAIVED = "waived"


# ==================== REQUEST SCHEMAS ====================

class FineMarkPaidRequest(BaseModel):
    """Schema for marking fine as paid."""
    payment_method: Optional[str] = Field(None, max_length=50)
    notes: Optional[str] = None


class FineWaiveRequest(BaseModel):
    """Schema for waiving a fine."""
    reason: str = Field(..., min_length=1)


# ==================== RESPONSE SCHEMAS ====================

class FineResponse(BaseModel):
    """Schema for fine response."""
    id: int
    user_id: int
    loan_id: Optional[int] = None
    amount: float
    reason: str
    status: str
    issued_date: date
    paid_date: Optional[date] = None
    waived_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class FineDetailResponse(BaseModel):
    """Schema for detailed fine response with user and loan info."""
    id: int
    user_id: int
    user_name: str
    user_email: str
    loan_id: Optional[int] = None
    book_title: Optional[str] = None
    copy_number: Optional[str] = None
    amount: float
    reason: str
    status: str
    issued_date: date
    paid_date: Optional[date] = None
    waived_by: Optional[int] = None
    waived_by_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class FineSummaryResponse(BaseModel):
    """Schema for user fine summary."""
    user_id: int
    total_fines: int
    unpaid_fines: int
    total_unpaid_amount: float
    paid_fines: int
    waived_fines: int


class FineListResponse(BaseModel):
    """Schema for paginated fine list."""
    fines: list[FineDetailResponse]
    total: int
    page: int
    page_size: int
    summary: Optional[FineSummaryResponse] = None
