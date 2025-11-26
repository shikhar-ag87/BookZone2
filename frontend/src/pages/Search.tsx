/**
 * Search page with fuzzy search functionality.
 */
import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import { BookDetail } from "../types";
import { getBookCoverUrl, getPlaceholderCover } from "../utils/bookCover";
import "./Search.css";

export function Search() {
    const [query, setQuery] = useState("");
    const [books, setBooks] = useState<BookDetail[]>([]);
    const [loading, setLoading] = useState(false);
    const [searched, setSearched] = useState(false);

    const handleSearch = async (e: React.FormEvent) => {
        e.preventDefault();

        if (!query.trim()) return;

        setLoading(true);
        setSearched(true);

        try {
            const params = new URLSearchParams({ query: query.trim() });
            const data = await api.get<any>(`/books/search?${params}`, false);
            // Backend returns {results: [...], count: ...}
            const results = data?.results || data || [];
            setBooks(results);
        } catch (err) {
            console.error("Search failed:", err);
            setBooks([]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container">
            <div className="search-header">
                <h1>Search Books</h1>
                <p>Find books using our intelligent fuzzy search</p>
            </div>

            <form onSubmit={handleSearch} className="search-form card">
                <input
                    type="text"
                    className="search-input input"
                    placeholder="Search by title, author, ISBN..."
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    autoFocus
                />
                <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={loading || !query.trim()}
                >
                    {loading ? <span className="spinner"></span> : "Search"}
                </button>
            </form>

            {searched && (
                <div className="search-results">
                    <h2>
                        {loading
                            ? "Searching..."
                            : `Found ${books.length} result${
                                  books.length !== 1 ? "s" : ""
                              }`}
                    </h2>

                    {books.length > 0 ? (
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
                                                getBookCoverUrl(
                                                    book.isbn,
                                                    "M"
                                                ) ||
                                                getPlaceholderCover(book.title)
                                            }
                                            alt={book.title}
                                            onError={(e) => {
                                                e.currentTarget.src =
                                                    getPlaceholderCover(
                                                        book.title
                                                    );
                                            }}
                                        />
                                    </div>
                                    <div className="book-info">
                                        <h3 className="book-title">
                                            {book.title}
                                        </h3>
                                        {book.authors &&
                                            book.authors.length > 0 && (
                                                <p className="book-author">
                                                    {book.authors
                                                        .map((a) => a.name)
                                                        .join(", ")}
                                                </p>
                                            )}
                                        {book.isbn && (
                                            <p className="book-isbn">
                                                ISBN: {book.isbn}
                                            </p>
                                        )}
                                        <div className="book-availability">
                                            {book.available_copies_count > 0 ? (
                                                <span className="badge badge-success">
                                                    {
                                                        book.available_copies_count
                                                    }{" "}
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
                    ) : (
                        !loading && (
                            <div className="empty-state card">
                                <p>
                                    No books found matching "{query}". Try
                                    different keywords.
                                </p>
                            </div>
                        )
                    )}
                </div>
            )}
        </div>
    );
}
