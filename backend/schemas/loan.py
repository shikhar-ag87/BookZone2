"""
Pydantic schemas for loan-related requests and responses.
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime, date
from enum import Enum


class LoanStatus(str, Enum):
    """Loan status enumeration."""
    ACTIVE = "active"
    RETURNED = "returned"
    OVERDUE = "overdue"


# ==================== REQUEST SCHEMAS ====================

class LoanCreateRequest(BaseModel):
    """Schema for creating a loan (checkout)."""
    copy_id: int = Field(..., gt=0)


class LoanReturnRequest(BaseModel):
    """Schema for returning a book."""
    notes: Optional[str] = None


class LoanRenewRequest(BaseModel):
    """Schema for renewing a loan."""
    pass  # No additional data needed


# ==================== RESPONSE SCHEMAS ====================

class LoanResponse(BaseModel):
    """Schema for loan response."""
    id: int
    user_id: int
    copy_id: int
    checkout_date: date
    due_date: date
    return_date: Optional[date] = None
    renewal_count: int
    status: str
    checked_out_by: Optional[int] = None
    returned_to: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    # Computed fields
    is_overdue: bool = False
    days_overdue: int = 0
    
    model_config = ConfigDict(from_attributes=True)


class LoanDetailResponse(BaseModel):
    """Schema for detailed loan response with book and user info."""
    id: int
    user_id: int
    user_name: str
    user_email: str
    copy_id: int
    book_id: int
    book_title: str
    book_isbn: Optional[str] = None
    copy_number: str
    checkout_date: date
    due_date: date
    return_date: Optional[date] = None
    renewal_count: int
    status: str
    checked_out_by: Optional[int] = None
    checked_out_by_name: Optional[str] = None
    returned_to: Optional[int] = None
    returned_to_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    # Computed fields
    is_overdue: bool = False
    days_overdue: int = 0
    fine_amount: float = 0.0
    
    model_config = ConfigDict(from_attributes=True)


class LoanListResponse(BaseModel):
    """Schema for paginated loan list."""
    loans: list[LoanDetailResponse]
    total: int
    page: int
    page_size: int
