"""
Loans router for checkout, return, and renew operations.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from datetime import datetime, date, timedelta
from typing import Optional
import logging

from supabase_client import supabase_client
from schemas import (
    LoanCreateRequest,
    LoanReturnRequest,
    LoanRenewRequest,
    LoanResponse,
    LoanDetailResponse,
    LoanListResponse
)
from dependencies import get_current_active_user, require_librarian_or_admin
from services.fine_service import fine_service
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


async def _enrich_loan_detail(loan: dict) -> dict:
    """Helper to enrich loan with user and book info."""
    # Get user info
    user = await supabase_client.select_one("users", filters={"id": loan["user_id"]})
    
    # Get copy and book info
    copy = await supabase_client.select_one("book_copies", filters={"id": loan["copy_id"]})
    book = await supabase_client.select_one("books", filters={"id": copy["book_id"]}) if copy else None
    
    # Get librarian names
    checked_out_by_name = None
    if loan.get("checked_out_by"):
        checked_out_by_user = await supabase_client.select_one("users", filters={"id": loan["checked_out_by"]})
        checked_out_by_name = checked_out_by_user["full_name"] if checked_out_by_user else None
    
    returned_to_name = None
    if loan.get("returned_to"):
        returned_to_user = await supabase_client.select_one("users", filters={"id": loan["returned_to"]})
        returned_to_name = returned_to_user["full_name"] if returned_to_user else None
    
    # Calculate overdue info
    due_date = loan["due_date"]
    if isinstance(due_date, str):
        due_date = datetime.fromisoformat(due_date).date()
    
    today = date.today()
    is_overdue = today > due_date and loan["status"] == "active"
    days_overdue = max(0, (today - due_date).days) if is_overdue else 0
    
    # Calculate fine amount
    fine_amount = 0.0
    if is_overdue:
        fine = await fine_service.calculate_overdue_fine(loan)
        fine_amount = float(fine)
    
    return {
        **loan,
        "user_name": user["full_name"] if user else "Unknown",
        "user_email": user["email"] if user else "Unknown",
        "book_id": book["id"] if book else 0,
        "book_title": book["title"] if book else "Unknown",
        "book_isbn": book.get("isbn") if book else None,
        "copy_number": copy["copy_number"] if copy else "Unknown",
        "checked_out_by_name": checked_out_by_name,
        "returned_to_name": returned_to_name,
        "is_overdue": is_overdue,
        "days_overdue": days_overdue,
        "fine_amount": fine_amount
    }


@router.get("", response_model=LoanListResponse)
async def list_loans(
    status_filter: Optional[str] = Query(None, alias="status"),
    user_id: Optional[int] = Query(None),
    overdue: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=settings.max_page_size),
    current_user: dict = Depends(get_current_active_user)
):
    """
    List loans. Members see only their loans; librarians/admins see all.
    """
    try:
        query = supabase_client.client.table("loans").select("*", count="exact")
        
        # Members can only see their own loans
        if current_user["role"] == "member":
            query = query.eq("user_id", current_user["id"])
        elif user_id:  # Librarians/admins can filter by user
            query = query.eq("user_id", user_id)
        
        # Apply filters
        if status_filter:
            query = query.eq("status", status_filter)
        
        if overdue:
            query = query.eq("status", "active").lt("due_date", date.today().isoformat())
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1).order("checkout_date", desc=True)
        
        response = query.execute()
        
        # Enrich loans with details
        enriched_loans = []
        for loan in (response.data or []):
            enriched = await _enrich_loan_detail(loan)
            enriched_loans.append(LoanDetailResponse(**enriched))
        
        total = response.count if hasattr(response, 'count') else len(enriched_loans)
        
        return LoanListResponse(
            loans=enriched_loans,
            total=total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        logger.error(f"Error listing loans: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list loans: {str(e)}"
        )


@router.post("", response_model=LoanDetailResponse, status_code=status.HTTP_201_CREATED)
async def checkout_book(
    request: LoanCreateRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Checkout a book. Members can checkout for themselves.
    """
    try:
        # Check if copy exists and is available
        copy = await supabase_client.select_one("book_copies", filters={"id": request.copy_id})
        
        if not copy:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book copy not found"
            )
        
        if copy["status"] != "available":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Book copy is not available (status: {copy['status']})"
            )
        
        # Check if user can checkout (no blocking fines)
        can_checkout, reason = await fine_service.can_user_checkout(current_user["id"])
        if not can_checkout:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=reason
            )
        
        # Get system settings
        settings_dict = await fine_service.get_system_settings()
        loan_period_days = int(settings_dict.get("loan_period_days", "14"))
        max_books = int(settings_dict.get("max_books_per_member", "5"))
        
        # Check active loan limit
        active_loans = await supabase_client.select(
            "loans",
            filters={"user_id": current_user["id"], "status": "active"}
        )
        
        if len(active_loans) >= max_books:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Maximum active loans reached ({max_books})"
            )
        
        # Create loan
        checkout_date = date.today()
        due_date = checkout_date + timedelta(days=loan_period_days)
        
        loan_data = {
            "user_id": current_user["id"],
            "copy_id": request.copy_id,
            "checkout_date": checkout_date.isoformat(),
            "due_date": due_date.isoformat(),
            "status": "active",
            "renewal_count": 0,
            "checked_out_by": current_user["id"] if current_user["role"] in ["librarian", "admin"] else None,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        loan = await supabase_client.insert("loans", loan_data)
        
        # Update copy status
        await supabase_client.update(
            "book_copies",
            {"status": "borrowed", "updated_at": datetime.utcnow().isoformat()},
            {"id": request.copy_id}
        )
        
        logger.info(f"Book checked out: copy {request.copy_id} by user {current_user['email']}")
        
        # Return enriched loan
        enriched = await _enrich_loan_detail(loan)
        return LoanDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking out book: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Checkout failed: {str(e)}"
        )


@router.post("/{loan_id}/return", response_model=LoanDetailResponse)
async def return_book(
    loan_id: int,
    request: LoanReturnRequest,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    Process book return. Requires librarian or admin role.
    """
    try:
        loan = await supabase_client.select_one("loans", filters={"id": loan_id})
        
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        if loan["status"] != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Loan is not active"
            )
        
        # Update loan
        return_date = date.today()
        updated_loans = await supabase_client.update(
            "loans",
            {
                "return_date": return_date.isoformat(),
                "status": "returned",
                "returned_to": current_user["id"],
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": loan_id}
        )
        
        # Update copy status back to available
        await supabase_client.update(
            "book_copies",
            {"status": "available", "updated_at": datetime.utcnow().isoformat()},
            {"id": loan["copy_id"]}
        )
        
        # Create fine if overdue
        due_date = loan["due_date"]
        if isinstance(due_date, str):
            due_date = datetime.fromisoformat(due_date).date()
        
        if return_date > due_date:
            fine_amount = await fine_service.calculate_overdue_fine(loan)
            if fine_amount > 0:
                fine_data = {
                    "user_id": loan["user_id"],
                    "loan_id": loan_id,
                    "amount": float(fine_amount),
                    "reason": f"Overdue return",
                    "status": "unpaid",
                    "issued_date": return_date.isoformat(),
                    "created_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat()
                }
                await supabase_client.insert("fines", fine_data)
        
        logger.info(f"Book returned: loan {loan_id} by {current_user['email']}")
        
        enriched = await _enrich_loan_detail(updated_loans[0])
        return LoanDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error returning book: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Return failed: {str(e)}"
        )


@router.post("/{loan_id}/renew", response_model=LoanDetailResponse)
async def renew_loan(
    loan_id: int,
    request: LoanRenewRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Renew a loan. Members can renew their own loans.
    """
    try:
        loan = await supabase_client.select_one("loans", filters={"id": loan_id})
        
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        # Members can only renew their own loans
        if current_user["role"] == "member" and loan["user_id"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only renew your own loans"
            )
        
        if loan["status"] != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only renew active loans"
            )
        
        # Check renewal limit
        settings_dict = await fine_service.get_system_settings()
        max_renewals = int(settings_dict.get("max_renewals", "2"))
        
        if loan["renewal_count"] >= max_renewals:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Maximum renewals reached ({max_renewals})"
            )
        
        # Check if book has pending reservations
        copy = await supabase_client.select_one("book_copies", filters={"id": loan["copy_id"]})
        pending_reservation = await supabase_client.select_one(
            "reservations",
            filters={"book_id": copy["book_id"], "status": "active"}
        )
        
        if pending_reservation:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot renew - book has pending reservations"
            )
        
        # Extend due date
        loan_period_days = int(settings_dict.get("loan_period_days", "14"))
        current_due_date = loan["due_date"]
        if isinstance(current_due_date, str):
            current_due_date = datetime.fromisoformat(current_due_date).date()
        
        new_due_date = current_due_date + timedelta(days=loan_period_days)
        
        updated_loans = await supabase_client.update(
            "loans",
            {
                "due_date": new_due_date.isoformat(),
                "renewal_count": loan["renewal_count"] + 1,
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": loan_id}
        )
        
        logger.info(f"Loan renewed: {loan_id} by user {current_user['email']}")
        
        enriched = await _enrich_loan_detail(updated_loans[0])
        return LoanDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error renewing loan: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Renewal failed: {str(e)}"
        )


@router.get("/{loan_id}", response_model=LoanDetailResponse)
async def get_loan(
    loan_id: int,
    current_user: dict = Depends(get_current_active_user)
):
    """Get loan details."""
    try:
        loan = await supabase_client.select_one("loans", filters={"id": loan_id})
        
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        # Members can only see their own loans
        if current_user["role"] == "member" and loan["user_id"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        enriched = await _enrich_loan_detail(loan)
        return LoanDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting loan: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get loan: {str(e)}"
        )
