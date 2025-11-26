"""
Recommendation service for trending books and personalized recommendations.
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from collections import Counter
import logging

from supabase_client import supabase_client

logger = logging.getLogger(__name__)


class RecommendationService:
    """
    Service for generating book recommendations and trending lists.
    """
    
    async def get_trending_books(self, days: int = 7, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get trending books based on recent borrowing activity.
        
        Args:
            days: Number of days to look back
            limit: Maximum number of books to return
        
        Returns:
            List of trending books with borrow counts
        """
        try:
            # Calculate date threshold
            threshold_date = (datetime.now() - timedelta(days=days)).date().isoformat()
            
            # Get recent loans
            response = supabase_client.client.table("loans").select(
                "copy_id, book_copies!inner(book_id)"
            ).gte("checkout_date", threshold_date).execute()
            
            loans = response.data or []
            
            # Count borrows per book
            book_borrow_counts = Counter()
            for loan in loans:
                if loan.get("book_copies"):
                    book_id = loan["book_copies"]["book_id"]
                    book_borrow_counts[book_id] += 1
            
            # Get top books
            top_book_ids = [book_id for book_id, _ in book_borrow_counts.most_common(limit)]
            
            if not top_book_ids:
                return []
            
            # Fetch book details
            books_response = supabase_client.client.table("books").select(
                """
                *,
                book_authors(author_id, authors(name)),
                book_genres(genre_id, genres(name))
                """
            ).in_("id", top_book_ids).execute()
            
            books = books_response.data or []
            
            # Add borrow counts and popularity scores
            trending_books = []
            for book in books:
                borrow_count = book_borrow_counts[book["id"]]
                book["borrow_count"] = borrow_count
                book["popularity_score"] = float(borrow_count) / days * 10  # Normalized score
                
                # Extract author and genre names
                book["authors"] = [
                    author_rel["authors"]["name"]
                    for author_rel in book.get("book_authors", [])
                    if author_rel.get("authors")
                ]
                book["genres"] = [
                    genre_rel["genres"]["name"]
                    for genre_rel in book.get("book_genres", [])
                    if genre_rel.get("genres")
                ]
                
                trending_books.append(book)
            
            # Sort by borrow count
            trending_books.sort(key=lambda x: x["borrow_count"], reverse=True)
            
            return trending_books
        
        except Exception as e:
            logger.error(f"Error getting trending books: {e}")
            return []
    
    async def get_recommended_for_user(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get personalized book recommendations for a user.
        Based on genre preferences and trending books.
        
        Args:
            user_id: User ID
            limit: Maximum number of recommendations
        
        Returns:
            List of recommended books with scores
        """
        try:
            # Get user's genre preferences
            prefs_response = supabase_client.client.table("user_genre_preferences").select(
                "genre_id, preference_score"
            ).eq("user_id", user_id).execute()
            
            user_prefs = prefs_response.data or []
            
            if not user_prefs:
                # No preferences set, return general trending books
                trending = await self.get_trending_books(limit=limit)
                for book in trending:
                    book["recommendation_score"] = book["popularity_score"]
                    book["reason"] = "Trending in library"
                return trending
            
            # Get trending books
            trending_books = await self.get_trending_books(days=14, limit=50)
            
            # Get books user has already borrowed
            borrowed_response = supabase_client.client.table("loans").select(
                "book_copies!inner(book_id)"
            ).eq("user_id", user_id).execute()
            
            borrowed_book_ids = set()
            for loan in (borrowed_response.data or []):
                if loan.get("book_copies"):
                    borrowed_book_ids.add(loan["book_copies"]["book_id"])
            
            # Score books based on user preferences
            recommended_books = []
            
            for book in trending_books:
                # Skip already borrowed books
                if book["id"] in borrowed_book_ids:
                    continue
                
                # Get book's genres
                book_genre_ids = [
                    genre_rel["genre_id"]
                    for genre_rel in book.get("book_genres", [])
                ]
                
                # Calculate recommendation score
                preference_score = 0
                matching_genres = []
                
                for pref in user_prefs:
                    if pref["genre_id"] in book_genre_ids:
                        preference_score += pref["preference_score"]
                        matching_genres.append(pref["genre_id"])
                
                if preference_score > 0:
                    # Combine preference score with popularity
                    recommendation_score = (
                        preference_score * 2 +  # Weight user preferences heavily
                        book.get("popularity_score", 0)
                    )
                    
                    book["recommendation_score"] = recommendation_score
                    book["reason"] = f"Matches your favorite genres"
                    recommended_books.append(book)
            
            # Sort by recommendation score
            recommended_books.sort(key=lambda x: x["recommendation_score"], reverse=True)
            
            # If not enough personalized recommendations, add trending books
            if len(recommended_books) < limit:
                for book in trending_books:
                    if book["id"] not in borrowed_book_ids and book not in recommended_books:
                        book["recommendation_score"] = book.get("popularity_score", 0)
                        book["reason"] = "Popular in library"
                        recommended_books.append(book)
                        if len(recommended_books) >= limit:
                            break
            
            return recommended_books[:limit]
        
        except Exception as e:
            logger.error(f"Error getting recommendations for user: {e}")
            return []
    
    async def get_similar_books(self, book_id: int, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Get books similar to a given book (same genres/authors).
        
        Args:
            book_id: Book ID to find similar books for
            limit: Maximum number of similar books
        
        Returns:
            List of similar books
        """
        try:
            # Get book's genres and authors
            book_response = supabase_client.client.table("books").select(
                """
                *,
                book_authors(author_id),
                book_genres(genre_id)
                """
            ).eq("id", book_id).single().execute()
            
            if not book_response.data:
                return []
            
            book = book_response.data
            genre_ids = [g["genre_id"] for g in book.get("book_genres", [])]
            author_ids = [a["author_id"] for a in book.get("book_authors", [])]
            
            # Find books with same genres or authors
            similar_books = []
            
            if genre_ids:
                genre_books_response = supabase_client.client.table("books").select(
                    """
                    *,
                    book_authors(author_id, authors(name)),
                    book_genres(genre_id, genres(name))
                    """
                ).neq("id", book_id).limit(limit * 2).execute()
                
                for candidate in (genre_books_response.data or []):
                    candidate_genres = [g["genre_id"] for g in candidate.get("book_genres", [])]
                    candidate_authors = [a["author_id"] for a in candidate.get("book_authors", [])]
                    
                    # Calculate similarity score
                    genre_overlap = len(set(genre_ids) & set(candidate_genres))
                    author_overlap = len(set(author_ids) & set(candidate_authors))
                    
                    similarity_score = genre_overlap * 2 + author_overlap * 3
                    
                    if similarity_score > 0:
                        candidate["similarity_score"] = similarity_score
                        similar_books.append(candidate)
            
            # Sort by similarity
            similar_books.sort(key=lambda x: x.get("similarity_score", 0), reverse=True)
            
            return similar_books[:limit]
        
        except Exception as e:
            logger.error(f"Error getting similar books: {e}")
            return []


# Global recommendation service instance
recommendation_service = RecommendationService()
