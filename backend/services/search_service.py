"""
Search service for fuzzy book and author search.
Combines database trigram matching with Python-based ranking.
"""
from typing import List, Dict, Any, Optional
from rapidfuzz import fuzz
import logging

from supabase_client import supabase_client

logger = logging.getLogger(__name__)


class SearchService:
    """
    Handles fuzzy search for books and authors.
    Uses PostgreSQL trigram similarity + Python fuzzy matching for ranking.
    """
    
    async def search_books(
        self,
        query: str,
        limit: int = 20,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform fuzzy search on books by title and author.
        
        Args:
            query: Search query string
            limit: Maximum number of results
            filters: Additional filters (genre_ids, year range, etc.)
        
        Returns:
            List of books with relevance scores
        """
        if not query or len(query.strip()) < 2:
            return []
        
        query = query.strip().lower()
        
        try:
            # Search in books table using ILIKE and trigram similarity
            # Note: In production, we'd use to_tsvector and similarity() functions
            search_pattern = f"%{query}%"
            
            # Get books matching title
            books_query = supabase_client.client.table("books").select(
                """
                *,
                book_authors(author_id, authors(id, name)),
                book_genres(genre_id, genres(id, name))
                """
            ).ilike("title", search_pattern)
            
            # Apply additional filters if provided
            if filters:
                if filters.get("genre_ids"):
                    books_query = books_query.in_("book_genres.genre_id", filters["genre_ids"])
                if filters.get("min_year"):
                    books_query = books_query.gte("publication_year", filters["min_year"])
                if filters.get("max_year"):
                    books_query = books_query.lte("publication_year", filters["max_year"])
            
            books_query = books_query.limit(limit * 2)  # Get more for re-ranking
            books_response = books_query.execute()
            
            # Also search authors
            authors_query = supabase_client.client.table("authors").select(
                "*, book_authors(book_id)"
            ).ilike("name", search_pattern).limit(50)
            authors_response = authors_query.execute()
            
            # Collect book IDs from matching authors
            author_book_ids = set()
            if authors_response.data:
                for author in authors_response.data:
                    if author.get("book_authors"):
                        for ba in author["book_authors"]:
                            author_book_ids.add(ba["book_id"])
            
            # Get books by author IDs
            if author_book_ids:
                author_books_query = supabase_client.client.table("books").select(
                    """
                    *,
                    book_authors(author_id, authors(id, name)),
                    book_genres(genre_id, genres(id, name))
                    """
                ).in_("id", list(author_book_ids)).limit(limit)
                author_books_response = author_books_query.execute()
                
                # Merge results
                all_books = list(books_response.data or [])
                if author_books_response.data:
                    # Avoid duplicates
                    existing_ids = {b["id"] for b in all_books}
                    for book in author_books_response.data:
                        if book["id"] not in existing_ids:
                            all_books.append(book)
            else:
                all_books = list(books_response.data or [])
            
            # Enrich books with copy count information
            for book in all_books:
                # Get available copies count
                copies_response = supabase_client.client.table("book_copies").select(
                    "id, status"
                ).eq("book_id", book["id"]).execute()
                
                copies = copies_response.data or []
                available_count = sum(1 for copy in copies if copy.get("status") == "available")
                
                book["available_copies_count"] = available_count
                book["total_copies_count"] = len(copies)
                
                # Format authors for easier display
                if book.get("book_authors"):
                    book["authors"] = [
                        author_rel["authors"] 
                        for author_rel in book["book_authors"] 
                        if author_rel.get("authors")
                    ]
                else:
                    book["authors"] = []
                
                # Format genres for easier display
                if book.get("book_genres"):
                    book["genres"] = [
                        genre_rel["genres"] 
                        for genre_rel in book["book_genres"] 
                        if genre_rel.get("genres")
                    ]
                else:
                    book["genres"] = []
            
            # Python-side fuzzy scoring and ranking
            scored_books = []
            for book in all_books:
                score = self._calculate_relevance_score(book, query)
                book["relevance_score"] = score
                scored_books.append(book)
            
            # Sort by relevance score
            scored_books.sort(key=lambda x: x["relevance_score"], reverse=True)
            
            return scored_books[:limit]
        
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def _calculate_relevance_score(self, book: Dict[str, Any], query: str) -> float:
        """
        Calculate relevance score using fuzzy matching.
        Higher score = more relevant.
        """
        score = 0.0
        title = book.get("title", "").lower()
        
        # Exact match bonus
        if query in title:
            score += 100
        
        # Title starts with query bonus
        if title.startswith(query):
            score += 90
        
        # Word boundary match
        words = title.split()
        for word in words:
            if word.startswith(query):
                score += 80
                break
        
        # Fuzzy match on title using token sort ratio
        title_score = fuzz.token_sort_ratio(query, title)
        score += title_score * 0.7
        
        # Check author names if available
        if book.get("book_authors"):
            for author_rel in book["book_authors"]:
                if author_rel.get("authors"):
                    author_name = author_rel["authors"].get("name", "").lower()
                    if query in author_name:
                        score += 70
                    author_score = fuzz.token_sort_ratio(query, author_name)
                    score += author_score * 0.5
        
        return score
    
    async def suggest_books(self, partial_query: str, limit: int = 5) -> List[str]:
        """
        Get search suggestions based on partial query.
        Returns list of suggested titles.
        """
        if not partial_query or len(partial_query) < 2:
            return []
        
        try:
            search_pattern = f"{partial_query}%"
            response = supabase_client.client.table("books").select("title").ilike(
                "title", search_pattern
            ).limit(limit).execute()
            
            return [book["title"] for book in (response.data or [])]
        
        except Exception as e:
            logger.error(f"Suggestion error: {e}")
            return []


# Global search service instance
search_service = SearchService()
