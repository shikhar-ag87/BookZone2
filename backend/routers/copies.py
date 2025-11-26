"""
Book copies router for managing physical inventory.
"""
from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
from typing import List
import logging

from supabase_client import supabase_client
from schemas import (
    BookCopyCreateRequest,
    BookCopyUpdateRequest,
    BookCopyResponse
)
from dependencies import require_librarian_or_admin

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/books/{book_id}/copies", response_model=List[BookCopyResponse])
async def list_book_copies(book_id: int):
    """List all copies of a specific book. Public endpoint."""
    try:
        copies = await supabase_client.select("book_copies", filters={"book_id": book_id})
        return [BookCopyResponse(**copy) for copy in copies]
    except Exception as e:
        logger.error(f"Error listing copies: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list copies: {str(e)}"
        )


@router.post("/books/{book_id}/copies", response_model=BookCopyResponse, status_code=status.HTTP_201_CREATED)
async def create_book_copy(
    book_id: int,
    request: BookCopyCreateRequest,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """Add a new physical copy of a book. Requires librarian or admin role."""
    try:
        # Verify book exists
        book = await supabase_client.select_one("books", filters={"id": book_id})
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        
        # Check if copy_number is unique
        existing_copy = await supabase_client.select_one(
            "book_copies",
            filters={"copy_number": request.copy_number}
        )
        if existing_copy:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Copy number already exists"
            )
        
        copy_data = {
            "book_id": book_id,
            "copy_number": request.copy_number,
            "condition": request.condition.value,
            "status": "available",
            "location": request.location,
            "acquisition_date": datetime.utcnow().date().isoformat(),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        copy = await supabase_client.insert("book_copies", copy_data)
        
        logger.info(f"Copy created: {request.copy_number} for book {book_id} by {current_user['email']}")
        
        return BookCopyResponse(**copy)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating copy: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create copy: {str(e)}"
        )


@router.patch("/{copy_id}", response_model=BookCopyResponse)
async def update_book_copy(
    copy_id: int,
    request: BookCopyUpdateRequest,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """Update copy status or condition. Requires librarian or admin role."""
    try:
        copy = await supabase_client.select_one("book_copies", filters={"id": copy_id})
        
        if not copy:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Copy not found"
            )
        
        update_data = {"updated_at": datetime.utcnow().isoformat()}
        
        if request.condition is not None:
            update_data["condition"] = request.condition.value
        if request.status is not None:
            update_data["status"] = request.status.value
        if request.location is not None:
            update_data["location"] = request.location
        
        updated_copies = await supabase_client.update("book_copies", update_data, {"id": copy_id})
        
        logger.info(f"Copy updated: {copy['copy_number']} by {current_user['email']}")
        
        return BookCopyResponse(**updated_copies[0])
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating copy: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update copy: {str(e)}"
        )


@router.delete("/{copy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book_copy(
    copy_id: int,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """Delete a book copy. Requires librarian or admin role."""
    try:
        copy = await supabase_client.select_one("book_copies", filters={"id": copy_id})
        
        if not copy:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Copy not found"
            )
        
        # Check if copy has active loans
        active_loan = await supabase_client.select_one(
            "loans",
            filters={"copy_id": copy_id, "status": "active"}
        )
        
        if active_loan:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete copy with active loan"
            )
        
        await supabase_client.delete("book_copies", {"id": copy_id})
        
        logger.info(f"Copy deleted: {copy['copy_number']} by {current_user['email']}")
        
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting copy: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete copy: {str(e)}"
        )
