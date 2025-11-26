"""
Analytics router for trending books, recommendations, and statistics.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Optional
import logging

from supabase_client import supabase_client
from schemas import (
    TrendingBookResponse,
    RecommendedBookResponse,
    DashboardStatsResponse,
    GenrePreferenceRequest
)
from dependencies import get_current_active_user
from services.recommendation_service import recommendation_service
from datetime import date

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/trending", response_model=List[TrendingBookResponse])
async def get_trending_books(
    days: int = Query(7, ge=1, le=90, description="Number of days to look back"),
    limit: int = Query(10, ge=1, le=50)
):
    """
    Get trending books based on recent borrowing activity.
    Public endpoint.
    """
    try:
        trending_books = await recommendation_service.get_trending_books(days=days, limit=limit)
        
        return [
            TrendingBookResponse(
                book_id=book["id"],
                title=book["title"],
                isbn=book.get("isbn"),
                cover_image_url=book.get("cover_image_url"),
                authors=book.get("authors", []),
                genres=book.get("genres", []),
                borrow_count=book["borrow_count"],
                popularity_score=book["popularity_score"]
            )
            for book in trending_books
        ]
    
    except Exception as e:
        logger.error(f"Error getting trending books: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get trending books: {str(e)}"
        )


@router.get("/recommended-for-me", response_model=List[RecommendedBookResponse])
async def get_recommended_books(
    limit: int = Query(10, ge=1, le=50),
    current_user: dict = Depends(get_current_active_user)
):
    """
    Get personalized book recommendations for the current user.
    Requires authentication.
    """
    try:
        recommended_books = await recommendation_service.get_recommended_for_user(
            user_id=current_user["id"],
            limit=limit
        )
        
        return [
            RecommendedBookResponse(
                book_id=book["id"],
                title=book["title"],
                isbn=book.get("isbn"),
                cover_image_url=book.get("cover_image_url"),
                authors=book.get("authors", []),
                genres=book.get("genres", []),
                recommendation_score=book["recommendation_score"],
                reason=book["reason"]
            )
            for book in recommended_books
        ]
    
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get recommendations: {str(e)}"
        )


@router.get("/dashboard-stats", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Get dashboard statistics based on user role.
    Members get personal stats; librarians/admins get system-wide stats.
    """
    try:
        stats = {}
        
        if current_user["role"] == "member":
            # Member personal stats
            active_loans = await supabase_client.select(
                "loans",
                filters={"user_id": current_user["id"], "status": "active"}
            )
            stats["active_loans"] = len(active_loans)
            
            # Count overdue loans
            today = date.today().isoformat()
            overdue_loans = [loan for loan in active_loans if loan["due_date"] < today]
            stats["overdue_loans"] = len(overdue_loans)
            
            # Total borrowed (all time)
            all_loans = await supabase_client.select(
                "loans",
                filters={"user_id": current_user["id"]}
            )
            stats["total_borrowed"] = len(all_loans)
            
            # Unpaid fines
            fines = await supabase_client.select(
                "fines",
                filters={"user_id": current_user["id"], "status": "unpaid"}
            )
            stats["unpaid_fines"] = sum(fine["amount"] for fine in fines)
            
            # Active reservations
            reservations = await supabase_client.select(
                "reservations",
                filters={"user_id": current_user["id"], "status": "active"}
            )
            stats["active_reservations"] = len(reservations)
            logger.info(f"Member {current_user['id']} has {len(reservations)} active reservations")
        
        else:
            # Librarian/Admin system-wide stats
            # Total books
            books = await supabase_client.select("books")
            stats["total_books"] = len(books)
            
            # Total copies
            copies = await supabase_client.select("book_copies")
            stats["total_copies"] = len(copies)
            
            # Available copies
            available_copies = [c for c in copies if c["status"] == "available"]
            stats["available_copies"] = len(available_copies)
            
            # Total members
            all_users = await supabase_client.select("users")
            members = [u for u in all_users if u["role"] == "member"]
            stats["total_members"] = len(members)
            
            # Active members
            active_members = [u for u in members if u["status"] == "active"]
            stats["active_members"] = len(active_members)
            
            # Today's checkouts
            today = date.today().isoformat()
            today_loans = supabase_client.client.table("loans").select("id", count="exact").eq(
                "checkout_date", today
            ).execute()
            stats["total_loans_today"] = today_loans.count if hasattr(today_loans, 'count') else 0
            
            # Today's returns
            today_returns = supabase_client.client.table("loans").select("id", count="exact").eq(
                "return_date", today
            ).execute()
            stats["total_returns_today"] = today_returns.count if hasattr(today_returns, 'count') else 0
            
            # Overdue items
            active_loans = await supabase_client.select("loans", filters={"status": "active"})
            overdue_items = [loan for loan in active_loans if loan["due_date"] < today]
            stats["overdue_items"] = len(overdue_items)
            
            # Pending reservations
            reservations = await supabase_client.select("reservations", filters={"status": "active"})
            stats["pending_reservations"] = len(reservations)
            
            # Total fines collected (paid fines)
            paid_fines = await supabase_client.select("fines", filters={"status": "paid"})
            stats["total_fines_collected"] = sum(fine["amount"] for fine in paid_fines)
        
        return DashboardStatsResponse(**stats)
    
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dashboard stats: {str(e)}"
        )


@router.post("/genre-preferences")
async def set_genre_preferences(
    preferences: List[GenrePreferenceRequest],
    current_user: dict = Depends(get_current_active_user)
):
    """
    Set or update user's genre preferences for personalized recommendations.
    """
    try:
        # Delete existing preferences
        await supabase_client.delete("user_genre_preferences", {"user_id": current_user["id"]})
        
        # Insert new preferences
        if preferences:
            preference_data = [
                {
                    "user_id": current_user["id"],
                    "genre_id": pref.genre_id,
                    "preference_score": pref.preference_score
                }
                for pref in preferences
            ]
            await supabase_client.insert_many("user_genre_preferences", preference_data)
        
        logger.info(f"Genre preferences updated for user {current_user['email']}")
        
        return {
            "message": "Genre preferences updated successfully",
            "count": len(preferences)
        }
    
    except Exception as e:
        logger.error(f"Error setting genre preferences: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set genre preferences: {str(e)}"
        )


@router.get("/genre-preferences")
async def get_genre_preferences(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Get current user's genre preferences.
    """
    try:
        preferences = await supabase_client.select(
            "user_genre_preferences",
            filters={"user_id": current_user["id"]}
        )
        
        # Enrich with genre names
        enriched_preferences = []
        for pref in preferences:
            genre = await supabase_client.select_one("genres", filters={"id": pref["genre_id"]})
            enriched_preferences.append({
                "genre_id": pref["genre_id"],
                "genre_name": genre["name"] if genre else "Unknown",
                "preference_score": pref["preference_score"]
            })
        
        return {
            "preferences": enriched_preferences,
            "count": len(enriched_preferences)
        }
    
    except Exception as e:
        logger.error(f"Error getting genre preferences: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get genre preferences: {str(e)}"
        )


@router.get("/similar-books/{book_id}")
async def get_similar_books(
    book_id: int,
    limit: int = Query(5, ge=1, le=20)
):
    """
    Get books similar to the specified book.
    Public endpoint.
    """
    try:
        similar_books = await recommendation_service.get_similar_books(book_id, limit=limit)
        
        return {
            "book_id": book_id,
            "similar_books": similar_books,
            "count": len(similar_books)
        }
    
    except Exception as e:
        logger.error(f"Error getting similar books: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get similar books: {str(e)}"
        )
