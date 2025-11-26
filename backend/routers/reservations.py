"""
Reservations router for book holds management.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from datetime import datetime, timedelta
from typing import Optional
import logging

from supabase_client import supabase_client
from schemas import (
    ReservationCreateRequest,
    ReservationCancelRequest,
    ReservationFulfillRequest,
    ReservationDetailResponse,
    ReservationListResponse
)
from dependencies import get_current_active_user, require_librarian_or_admin
from services.fine_service import fine_service
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


async def _enrich_reservation_detail(reservation: dict) -> dict:
    """Helper to enrich reservation with user and book info."""
    user = await supabase_client.select_one("users", filters={"id": reservation["user_id"]})
    book = await supabase_client.select_one("books", filters={"id": reservation["book_id"]})
    
    # Calculate queue position
    earlier_reservations = supabase_client.client.table("reservations").select("id", count="exact").eq(
        "book_id", reservation["book_id"]
    ).eq("status", "active").lt("reservation_date", reservation["reservation_date"]).execute()
    
    queue_position = (earlier_reservations.count or 0) + 1 if reservation["status"] == "active" else None
    
    return {
        **reservation,
        "user_name": user["full_name"] if user else "Unknown",
        "user_email": user["email"] if user else "Unknown",
        "book_title": book["title"] if book else "Unknown",
        "book_isbn": book.get("isbn") if book else None,
        "queue_position": queue_position
    }


@router.get("", response_model=ReservationListResponse)
async def list_reservations(
    status_filter: Optional[str] = Query(None, alias="status"),
    user_id: Optional[int] = Query(None),
    book_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=settings.max_page_size),
    current_user: dict = Depends(get_current_active_user)
):
    """
    List reservations. Members see only their reservations; librarians/admins see all.
    """
    try:
        logger.info(f"list_reservations called by user_id={current_user['id']}, role={current_user['role']}")
        query = supabase_client.client.table("reservations").select("*", count="exact")
        
        # Members can only see their own reservations
        if current_user["role"] == "member":
            logger.info(f"Filtering reservations for member user_id={current_user['id']}")
            query = query.eq("user_id", current_user["id"])
        elif user_id:
            query = query.eq("user_id", user_id)
        
        if status_filter:
            query = query.eq("status", status_filter)
        if book_id:
            query = query.eq("book_id", book_id)
        
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1).order("reservation_date", desc=True)
        
        response = query.execute()
        logger.info(f"Found {len(response.data or [])} reservations")
        
        enriched_reservations = []
        for reservation in (response.data or []):
            enriched = await _enrich_reservation_detail(reservation)
            enriched_reservations.append(ReservationDetailResponse(**enriched))
        
        total = response.count if hasattr(response, 'count') else len(enriched_reservations)
        
        logger.info(f"Returning {len(enriched_reservations)} reservations to user")
        return ReservationListResponse(
            reservations=enriched_reservations,
            total=total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        logger.error(f"Error listing reservations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list reservations: {str(e)}"
        )


@router.post("", response_model=ReservationDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_reservation(
    request: ReservationCreateRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Create a reservation for a book. Members can create reservations.
    """
    try:
        # Verify book exists
        book = await supabase_client.select_one("books", filters={"id": request.book_id})
        
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        
        # Check if user already has an active reservation for this book
        existing_reservation = await supabase_client.select_one(
            "reservations",
            filters={"user_id": current_user["id"], "book_id": request.book_id, "status": "active"}
        )
        
        if existing_reservation:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You already have an active reservation for this book"
            )
        
        # Check if user currently has this book borrowed
        copies = await supabase_client.select("book_copies", filters={"book_id": request.book_id})
        copy_ids = [copy["id"] for copy in copies]
        
        if copy_ids:
            active_loan = await supabase_client.select_one(
                "loans",
                filters={"user_id": current_user["id"], "status": "active"}
            )
            if active_loan and active_loan["copy_id"] in copy_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You currently have this book borrowed"
                )
        
        # Get system settings for expiry
        settings_dict = await fine_service.get_system_settings()
        expiry_days = int(settings_dict.get("reservation_expiry_days", "3"))
        expiry_date = datetime.utcnow() + timedelta(days=expiry_days)
        
        # Create reservation
        reservation_data = {
            "user_id": current_user["id"],
            "book_id": request.book_id,
            "reservation_date": datetime.utcnow().isoformat(),
            "status": "active",
            "expiry_date": expiry_date.isoformat(),
            "notified": False,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        reservation = await supabase_client.insert("reservations", reservation_data)
        
        logger.info(f"Reservation created: book {request.book_id} by user {current_user['email']}")
        
        enriched = await _enrich_reservation_detail(reservation)
        return ReservationDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating reservation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create reservation: {str(e)}"
        )


@router.post("/{reservation_id}/cancel", response_model=ReservationDetailResponse)
async def cancel_reservation(
    reservation_id: int,
    request: ReservationCancelRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Cancel a reservation. Members can cancel their own; librarians/admins can cancel any.
    """
    try:
        reservation = await supabase_client.select_one("reservations", filters={"id": reservation_id})
        
        if not reservation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reservation not found"
            )
        
        # Members can only cancel their own reservations
        if current_user["role"] == "member" and reservation["user_id"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only cancel your own reservations"
            )
        
        if reservation["status"] != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reservation is not active"
            )
        
        updated_reservations = await supabase_client.update(
            "reservations",
            {
                "status": "cancelled",
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": reservation_id}
        )
        
        logger.info(f"Reservation cancelled: {reservation_id} by {current_user['email']}")
        
        enriched = await _enrich_reservation_detail(updated_reservations[0])
        return ReservationDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling reservation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel reservation: {str(e)}"
        )


@router.post("/{reservation_id}/fulfill", response_model=ReservationDetailResponse)
async def fulfill_reservation(
    reservation_id: int,
    request: ReservationFulfillRequest,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    Fulfill a reservation when book becomes available. Requires librarian or admin role.
    """
    try:
        reservation = await supabase_client.select_one("reservations", filters={"id": reservation_id})
        
        if not reservation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reservation not found"
            )
        
        if reservation["status"] != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reservation is not active"
            )
        
        # Verify copy belongs to the reserved book
        copy = await supabase_client.select_one("book_copies", filters={"id": request.copy_id})
        
        if not copy or copy["book_id"] != reservation["book_id"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Copy does not match reserved book"
            )
        
        if copy["status"] != "available":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Copy is not available"
            )
        
        # Update reservation
        updated_reservations = await supabase_client.update(
            "reservations",
            {
                "status": "fulfilled",
                "fulfilled_date": datetime.utcnow().isoformat(),
                "notified": True,
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": reservation_id}
        )
        
        # Update copy status to reserved
        await supabase_client.update(
            "book_copies",
            {"status": "reserved", "updated_at": datetime.utcnow().isoformat()},
            {"id": request.copy_id}
        )
        
        logger.info(f"Reservation fulfilled: {reservation_id} by {current_user['email']}")
        
        enriched = await _enrich_reservation_detail(updated_reservations[0])
        return ReservationDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fulfilling reservation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fulfill reservation: {str(e)}"
        )


@router.get("/{reservation_id}", response_model=ReservationDetailResponse)
async def get_reservation(
    reservation_id: int,
    current_user: dict = Depends(get_current_active_user)
):
    """Get reservation details."""
    try:
        reservation = await supabase_client.select_one("reservations", filters={"id": reservation_id})
        
        if not reservation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reservation not found"
            )
        
        # Members can only see their own reservations
        if current_user["role"] == "member" and reservation["user_id"] != current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        enriched = await _enrich_reservation_detail(reservation)
        return ReservationDetailResponse(**enriched)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting reservation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get reservation: {str(e)}"
        )
