"""
Books router for catalog management.
Handles book CRUD operations, search, and metadata.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional, List
from datetime import datetime
import logging

from supabase_client import supabase_client
from schemas import (
    BookCreateRequest,
    BookUpdateRequest,
    BookSearchRequest,
    BookResponse,
    BookDetailResponse,
    BookListResponse,
    GenreResponse,
    AuthorResponse,
    GenreCreate,
    AuthorCreate,
    BookCopyResponse
)
from dependencies import require_librarian_or_admin, get_current_active_user
from services.search_service import search_service
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=BookListResponse)
async def list_books(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=settings.max_page_size),
    title: Optional[str] = Query(None),
    author: Optional[str] = Query(None),
    genre_id: Optional[int] = Query(None),
    isbn: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    min_year: Optional[int] = Query(None),
    max_year: Optional[int] = Query(None),
):
    """
    List books with optional filtering and pagination.
    Public endpoint.
    """
    try:
        # Build query
        query = supabase_client.client.table("books").select("*", count="exact")
        
        # Apply filters
        if title:
            query = query.ilike("title", f"%{title}%")
        if isbn:
            query = query.eq("isbn", isbn)
        if language:
            query = query.eq("language", language)
        if min_year:
            query = query.gte("publication_year", min_year)
        if max_year:
            query = query.lte("publication_year", max_year)
        
        # Handle genre filtering
        if genre_id:
            # Get books in this genre
            genre_books = supabase_client.client.table("book_genres").select("book_id").eq("genre_id", genre_id).execute()
            book_ids = [bg["book_id"] for bg in (genre_books.data or [])]
            if book_ids:
                query = query.in_("id", book_ids)
            else:
                # No books in this genre
                return BookListResponse(books=[], total=0, page=page, page_size=page_size)
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1).order("created_at", desc=True)
        
        response = query.execute()
        
        books = []
        if response.data:
            for book_data in response.data:
                # Get available copies count for each book
                copies_response = supabase_client.client.table("book_copies")\
                    .select("id, status")\
                    .eq("book_id", book_data["id"])\
                    .execute()
                
                available_count = sum(1 for copy in copies_response.data if copy["status"] == "available")
                total_copies = len(copies_response.data)
                
                # Add availability info to book data
                book_data["available_copies_count"] = available_count
                book_data["total_copies_count"] = total_copies
                
                books.append(BookResponse(**book_data))
        
        total = response.count if hasattr(response, 'count') else len(books)
        
        return BookListResponse(
            books=books,
            total=total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        logger.error(f"Error listing books: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list books: {str(e)}"
        )


@router.get("/search")
async def search_books(query: str = Query(..., min_length=2), limit: int = Query(20, le=50)):
    """
    Fuzzy search for books by title or author.
    Public endpoint.
    """
    try:
        results = await search_service.search_books(query, limit=limit)
        return {"results": results, "count": len(results)}
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/{book_id}", response_model=BookDetailResponse)
async def get_book(book_id: int):
    """
    Get detailed book information including authors, genres, and copies.
    Public endpoint.
    """
    try:
        # Get book
        book = await supabase_client.select_one("books", filters={"id": book_id})
        
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        
        # Get authors
        authors_response = supabase_client.client.table("book_authors").select(
            "authors(*)"
        ).eq("book_id", book_id).execute()
        
        authors = [
            AuthorResponse(**author_rel["authors"])
            for author_rel in (authors_response.data or [])
            if author_rel.get("authors")
        ]
        
        # Get genres
        genres_response = supabase_client.client.table("book_genres").select(
            "genres(*)"
        ).eq("book_id", book_id).execute()
        
        genres = [
            GenreResponse(**genre_rel["genres"])
            for genre_rel in (genres_response.data or [])
            if genre_rel.get("genres")
        ]
        
        # Get copies
        copies = await supabase_client.select("book_copies", filters={"book_id": book_id})
        copy_responses = [BookCopyResponse(**copy) for copy in copies]
        
        # Count available copies
        available_count = sum(1 for copy in copies if copy["status"] == "available")
        
        return BookDetailResponse(
            **book,
            authors=authors,
            genres=genres,
            copies=copy_responses,
            available_copies_count=available_count,
            total_copies_count=len(copies)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting book: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get book: {str(e)}"
        )


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    request: BookCreateRequest,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    Add a new book to the catalog.
    Requires librarian or admin role.
    """
    try:
        # Create book
        book_data = {
            "isbn": request.isbn,
            "title": request.title,
            "description": request.description,
            "publisher": request.publisher,
            "publication_year": request.publication_year,
            "language": request.language,
            "page_count": request.page_count,
            "cover_image_url": request.cover_image_url,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        book = await supabase_client.insert("books", book_data)
        
        # Link authors
        if request.author_ids:
            author_links = [
                {"book_id": book["id"], "author_id": author_id}
                for author_id in request.author_ids
            ]
            await supabase_client.insert_many("book_authors", author_links)
        
        # Link genres
        if request.genre_ids:
            genre_links = [
                {"book_id": book["id"], "genre_id": genre_id}
                for genre_id in request.genre_ids
            ]
            await supabase_client.insert_many("book_genres", genre_links)
        
        logger.info(f"Book created: {book['title']} by {current_user['email']}")
        
        return BookResponse(**book)
    
    except Exception as e:
        logger.error(f"Error creating book: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create book: {str(e)}"
        )


@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    request: BookUpdateRequest,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    Update book information.
    Requires librarian or admin role.
    """
    try:
        book = await supabase_client.select_one("books", filters={"id": book_id})
        
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        
        # Build update data
        update_data = {"updated_at": datetime.utcnow().isoformat()}
        
        if request.isbn is not None:
            update_data["isbn"] = request.isbn
        if request.title is not None:
            update_data["title"] = request.title
        if request.description is not None:
            update_data["description"] = request.description
        if request.publisher is not None:
            update_data["publisher"] = request.publisher
        if request.publication_year is not None:
            update_data["publication_year"] = request.publication_year
        if request.language is not None:
            update_data["language"] = request.language
        if request.page_count is not None:
            update_data["page_count"] = request.page_count
        if request.cover_image_url is not None:
            update_data["cover_image_url"] = request.cover_image_url
        
        # Update book
        updated_books = await supabase_client.update("books", update_data, {"id": book_id})
        
        # Update authors if provided
        if request.author_ids is not None:
            # Delete existing links
            await supabase_client.delete("book_authors", {"book_id": book_id})
            # Add new links
            if request.author_ids:
                author_links = [
                    {"book_id": book_id, "author_id": author_id}
                    for author_id in request.author_ids
                ]
                await supabase_client.insert_many("book_authors", author_links)
        
        # Update genres if provided
        if request.genre_ids is not None:
            # Delete existing links
            await supabase_client.delete("book_genres", {"book_id": book_id})
            # Add new links
            if request.genre_ids:
                genre_links = [
                    {"book_id": book_id, "genre_id": genre_id}
                    for genre_id in request.genre_ids
                ]
                await supabase_client.insert_many("book_genres", genre_links)
        
        logger.info(f"Book updated: {book['title']} by {current_user['email']}")
        
        return BookResponse(**updated_books[0])
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating book: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update book: {str(e)}"
        )


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    Delete a book from the catalog.
    Requires librarian or admin role.
    """
    try:
        book = await supabase_client.select_one("books", filters={"id": book_id})
        
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found"
            )
        
        # Check if book has active loans
        active_loans = supabase_client.client.table("loans").select("id").eq(
            "status", "active"
        ).in_(
            "copy_id",
            supabase_client.client.table("book_copies").select("id").eq("book_id", book_id)
        ).execute()
        
        if active_loans.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete book with active loans"
            )
        
        # Delete book (cascade will handle related records)
        await supabase_client.delete("books", {"id": book_id})
        
        logger.info(f"Book deleted: {book['title']} by {current_user['email']}")
        
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting book: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete book: {str(e)}"
        )


# Genre endpoints
@router.get("/metadata/genres", response_model=List[GenreResponse])
async def list_genres():
    """List all genres. Public endpoint."""
    try:
        genres = await supabase_client.select("genres", order_by="name")
        return [GenreResponse(**genre) for genre in genres]
    except Exception as e:
        logger.error(f"Error listing genres: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list genres: {str(e)}"
        )


@router.post("/metadata/genres", response_model=GenreResponse, status_code=status.HTTP_201_CREATED)
async def create_genre(
    request: GenreCreate,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """Create a new genre. Requires librarian or admin role."""
    try:
        genre_data = {
            **request.model_dump(),
            "created_at": datetime.utcnow().isoformat()
        }
        genre = await supabase_client.insert("genres", genre_data)
        return GenreResponse(**genre)
    except Exception as e:
        logger.error(f"Error creating genre: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create genre: {str(e)}"
        )


# Author endpoints
@router.get("/metadata/authors", response_model=List[AuthorResponse])
async def list_authors():
    """List all authors. Public endpoint."""
    try:
        authors = await supabase_client.select("authors", order_by="name")
        return [AuthorResponse(**author) for author in authors]
    except Exception as e:
        logger.error(f"Error listing authors: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list authors: {str(e)}"
        )


@router.post("/metadata/authors", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
async def create_author(
    request: AuthorCreate,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """Create a new author. Requires librarian or admin role."""
    try:
        author_data = {
            **request.model_dump(),
            "created_at": datetime.utcnow().isoformat()
        }
        author = await supabase_client.insert("authors", author_data)
        return AuthorResponse(**author)
    except Exception as e:
        logger.error(f"Error creating author: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create author: {str(e)}"
        )
