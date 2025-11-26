/**
 * Book catalog page with filtering options.
 */
import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import { BookDetail, Genre, PaginatedResponse } from "../types";
import { getBookCoverUrl, getPlaceholderCover } from "../utils/bookCover";
import "./Catalog.css";

export function Catalog() {
    const [books, setBooks] = useState<BookDetail[]>([]);
    const [genres, setGenres] = useState<Genre[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    // Filters
    const [selectedGenre, setSelectedGenre] = useState("");
    const [language, setLanguage] = useState("");
    const [availability, setAvailability] = useState("");

    // Pagination
    const [page, setPage] = useState(1);
    const [total, setTotal] = useState(0);
    const pageSize = 12;

    useEffect(() => {
        fetchGenres();
    }, []);

    useEffect(() => {
        fetchBooks();
    }, [page, selectedGenre, language, availability]);

    const fetchGenres = async () => {
        try {
            const data = await api.get<Genre[]>(
                "/books/metadata/genres",
                false
            );
            setGenres(data);
        } catch (err) {
            console.error("Failed to fetch genres:", err);
        }
    };

    const fetchBooks = async () => {
        setLoading(true);
        setError("");

        try {
            const params = new URLSearchParams({
                page: page.toString(),
                page_size: pageSize.toString(),
                ...(selectedGenre && { genre_id: selectedGenre }),
                ...(language && { language }),
                ...(availability && { available_only: "true" }),
            });

            const data = await api.get<PaginatedResponse<BookDetail>>(
                `/books?${params}`,
                false
            );

            setBooks(data.books || []);
            setTotal(data.total);
        } catch (err) {
            setError("Failed to load books. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    const resetFilters = () => {
        setSelectedGenre("");
        setLanguage("");
        setAvailability("");
        setPage(1);
    };

    const totalPages = Math.ceil(total / pageSize);

    return (
        <div className="container">
            <div className="catalog-header">
                <h1>Book Catalog</h1>
                <p className="catalog-subtitle">
                    Browse our collection of {total} books
                </p>
            </div>

            <div className="catalog-filters card">
                <div className="filter-group">
                    <label className="form-label">Genre</label>
                    <select
                        className="select"
                        value={selectedGenre}
                        onChange={(e) => {
                            setSelectedGenre(e.target.value);
                            setPage(1);
                        }}
                    >
                        <option value="">All Genres</option>
                        {genres.map((genre) => (
                            <option key={genre.id} value={genre.id}>
                                {genre.name}
                            </option>
                        ))}
                    </select>
                </div>

                <div className="filter-group">
                    <label className="form-label">Language</label>
                    <select
                        className="select"
                        value={language}
                        onChange={(e) => {
                            setLanguage(e.target.value);
                            setPage(1);
                        }}
                    >
                        <option value="">All Languages</option>
                        <option value="English">English</option>
                        <option value="Spanish">Spanish</option>
                        <option value="French">French</option>
                        <option value="German">German</option>
                        <option value="Chinese">Chinese</option>
                    </select>
                </div>

                <div className="filter-group">
                    <label className="form-label">Availability</label>
                    <select
                        className="select"
                        value={availability}
                        onChange={(e) => {
                            setAvailability(e.target.value);
                            setPage(1);
                        }}
                    >
                        <option value="">All Books</option>
                        <option value="available">Available Only</option>
                    </select>
                </div>

                <div className="filter-actions">
                    <button
                        onClick={resetFilters}
                        className="btn btn-secondary"
                    >
                        Reset Filters
                    </button>
                </div>
            </div>

            {error && <div className="alert alert-error">{error}</div>}

            {loading ? (
                <div className="loading-container">
                    <div className="spinner"></div>
                </div>
            ) : books.length === 0 ? (
                <div className="empty-state card">
                    <p>No books found matching your criteria.</p>
                </div>
            ) : (
                <>
                    <div className="books-grid">
                        {books.map((book) => (
                            <Link
                                to={`/books/${book.id}`}
                                key={book.id}
                                className="book-card card"
                            >
                                <div className="book-cover">
                                    <img
                                        src={
                                            getBookCoverUrl(book.isbn, "M") ||
                                            getPlaceholderCover(book.title)
                                        }
                                        alt={book.title}
                                        onError={(e) => {
                                            e.currentTarget.src =
                                                getPlaceholderCover(book.title);
                                        }}
                                    />
                                </div>
                                <div className="book-info">
                                    <h3 className="book-title">{book.title}</h3>
                                    {book.authors &&
                                        book.authors.length > 0 && (
                                            <p className="book-author">
                                                {book.authors
                                                    .map((a) => a.name)
                                                    .join(", ")}
                                            </p>
                                        )}
                                    {book.genres && book.genres.length > 0 && (
                                        <div className="book-genres">
                                            {book.genres
                                                .slice(0, 2)
                                                .map((genre) => (
                                                    <span
                                                        key={genre.id}
                                                        className="badge badge-secondary"
                                                    >
                                                        {genre.name}
                                                    </span>
                                                ))}
                                        </div>
                                    )}
                                    <div className="book-availability">
                                        {book.available_copies_count > 0 ? (
                                            <span className="badge badge-success">
                                                {book.available_copies_count}{" "}
                                                available
                                            </span>
                                        ) : (
                                            <span className="badge badge-danger">
                                                Not available
                                            </span>
                                        )}
                                    </div>
                                </div>
                            </Link>
                        ))}
                    </div>

                    {totalPages > 1 && (
                        <div className="pagination">
                            <button
                                className="btn btn-secondary"
                                onClick={() =>
                                    setPage((p) => Math.max(1, p - 1))
                                }
                                disabled={page === 1}
                            >
                                Previous
                            </button>
                            <span className="pagination-info">
                                Page {page} of {totalPages}
                            </span>
                            <button
                                className="btn btn-secondary"
                                onClick={() =>
                                    setPage((p) => Math.min(totalPages, p + 1))
                                }
                                disabled={page === totalPages}
                            >
                                Next
                            </button>
                        </div>
                    )}
                </>
            )}
        </div>
    );
}
