"""
Fines router for fine management and payment processing.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from datetime import datetime, date
from typing import Optional
import logging

from supabase_client import supabase_client
from schemas import (
    FineMarkPaidRequest,
    FineWaiveRequest,
    FineDetailResponse,
    FineListResponse,
    FineSummaryResponse
)
from dependencies import get_current_active_user, require_librarian_or_admin, require_admin
from services.fine_service import fine_service
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


async def _enrich_fine_detail(fine: dict) -> dict:
    """Helper to enrich fine with user and loan info."""
    user = await supabase_client.select_one("users", filters={"id": fine["user_id"]})
    
    book_title = None
    copy_number = None
    waived_by_name = None
    
    if fine.get("loan_id"):
        loan = await supabase_client.select_one("loans", filters={"id": fine["loan_id"]})
        if loan:
            copy = await supabase_client.select_one("book_copies", filters={"id": loan["copy_id"]})
            if copy:
                book = await supabase_client.select_one("books", filters={"id": copy["book_id"]})
                book_title = book["title"] if book else None
                copy_number = copy["copy_number"]
    
    if fine.get("waived_by"):
        waived_by_user = await supabase_client.select_one("users", filters={"id": fine["waived_by"]})
        waived_by_name = waived_by_user["full_name"] if waived_by_user else None
    
    return {
        **fine,
        "user_name": user["full_name"] if user else "Unknown",
        "user_email": user["email"] if user else "Unknown",
        "book_title": book_title,
        "copy_number": copy_number,
        "waived_by_name": waived_by_name
    }


@router.get("", response_model=FineListResponse)
async def list_fines(
    status_filter: Optional[str] = Query(None, alias="status"),
    user_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=settings.max_page_size),
    current_user: dict = Depends(get_current_active_user)
):
    """
    List fines. Members see only their fines; librarians/admins see all.
    """
    try:
        query = supabase_client.client.table("fines").select("*", count="exact")
        
        # Members can only see their own fines
        if current_user["role"] == "member":
            query = query.eq("user_id", current_user["id"])
        elif user_id:
            query = query.eq("user_id", user_id)
        
        if status_filter:
            query = query.eq("status", status_filter)
        
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1).order("issued_date", desc=True)
        
        response = query.execute()
        
        enriched_fines = []
        for fine in (response.data or []):
            enriched = await _enrich_fine_detail(fine)
            enriched_fines.append(FineDetailResponse(**enriched))
        
        total = response.count if hasattr(response, 'count') else len(enriched_fines)
        
        # Get summary for the filtered user
        summary = None
        if current_user["role"] == "member":
            summary = await fine_service.get_user_fine_summary(current_user["id"])
            summary = FineSummaryResponse(**summary)
        elif user_id:
            summary = await fine_service.get_user_fine_summary(user_id)
            summary = FineSummaryResponse(**summary)
        
        return FineListResponse(
            fines=enriched_fines,
            total=total,
            page=page,
            page_size=page_size,
            summary=summary
        )
    
    except Exception as e:
        logger.error(f"Error listing fines: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list fines: {str(e)}"
        )


@router.get("/summary", response_model=FineSummaryResponse)
async def get_fine_summary(
    user_id: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Get fine summary. Members get their own summary; librarians/admins can specify user.
    """
    try:
        target_user_id = user_id
        
        # Members can only see their own summary
        if current_user["role"] == "member":
            target_user_id = current_user["id"]
        elif not target_user_id:
            target_user_id = current_user["id"]
        
        summary = await fine_service.get_user_fine_summary(target_user_id)
        return FineSummaryResponse(**summary)
    
    except Exception as e:
        logger.error(f"Error getting fine summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get fine summary: {str(e)}"
        )


@router.post("/{fine_id}/mark-paid", response_model=FineDetailResponse)
async def mark_fine_paid(
    fine_id: int,
    request: FineMarkPaidRequest,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    Mark a fine as paid. Requires librarian or admin role.
    """
    try:
        fine = await supabase_client.select_one("fines", filters={"id": fine_id})
        
        if not fine:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fine not found"
            )
        
        if fine["status"] != "unpaid":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Fine is already {fine['status']}"
            )
        
        updated_fines = await supabase_client.update(
            "fines",
            {
                "status": "paid",
                "paid_date": date.today().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": fine_id}
        )
        
        logger.info(f"Fine marked as paid: {fine_id} by {current_user['email']}")
        
        enriched = await _enrich_fine_detail(updated_fines[0])
        return FineDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marking fine as paid: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to mark fine as paid: {str(e)}"
        )


@router.post("/{fine_id}/waive", response_model=FineDetailResponse)
async def waive_fine(
    fine_id: int,
    request: FineWaiveRequest,
    current_user: dict = Depends(require_admin)
):
    """
    Waive a fine. Requires admin role.
    """
    try:
        fine = await supabase_client.select_one("fines", filters={"id": fine_id})
        
        if not fine:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fine not found"
            )
        
        if fine["status"] != "unpaid":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Fine is already {fine['status']}"
            )
        
        updated_fines = await supabase_client.update(
            "fines",
            {
                "status": "waived",
                "waived_by": current_user["id"],
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": fine_id}
        )
        
        logger.info(f"Fine waived: {fine_id} by {current_user['email']} - Reason: {request.reason}")
        
        enriched = await _enrich_fine_detail(updated_fines[0])
        return FineDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error waiving fine: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to waive fine: {str(e)}"
        )


@router.get("/{fine_id}", response_model=FineDetailResponse)
async def get_fine(
    fine_id: int,
    current_user: dict = Depends(get_current_active_user)
):
    """Get fine details."""
    try:
        fine = await supabase_client.select_one("fines", filters={"id": fine_id})
        
        if not fine:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fine not found"
            )
        
        # Members can only see their own fines
        if current_user["role"] == "member" and fine["user_id"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        enriched = await _enrich_fine_detail(fine)
        return FineDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting fine: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get fine: {str(e)}"
        )


@router.post("/process-overdue")
async def process_overdue_fines(
    current_user: dict = Depends(require_admin)
):
    """
    Manually trigger overdue fine processing.
    Should normally run as a scheduled task. Requires admin role.
    """
    try:
        fines_created = await fine_service.process_overdue_loans()
        
        logger.info(f"Overdue processing triggered by {current_user['email']}: {fines_created} fines created")
        
        return {
            "message": "Overdue processing completed",
            "fines_created": fines_created
        }
    
    except Exception as e:
        logger.error(f"Error processing overdue fines: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process overdue fines: {str(e)}"
        )
