import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import api from "../services/api";
import { getBookCoverUrl, getPlaceholderCover } from "../utils/bookCover";
import "./Search.css";
import "./Catalog.css";

interface Book {
    id: number;
    isbn?: string;
    title: string;
    description?: string;
    publisher?: string;
    publication_year?: number;
    language?: string;
    page_count?: number;
    authors?: string[];
    genres?: string[];
    available_copies_count?: number;
    total_copies_count?: number;
}

interface GenrePreference {
    genre_id: number;
    genre_name: string;
    preference_score: number;
}

const Recommendations: React.FC = () => {
    const { user } = useAuth();
    const [books, setBooks] = useState<Book[]>([]);
    const [preferences, setPreferences] = useState<GenrePreference[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        if (user?.role === "member") {
            fetchRecommendations();
        } else {
            setError("Recommendations are only available for members");
            setLoading(false);
        }
    }, [user]);

    const fetchRecommendations = async () => {
        try {
            setLoading(true);
            setError(null);

            // Fetch user's genre preferences
            const prefs = await api.get<GenrePreference[]>(
                "/users/me/genre-preferences"
            );
            setPreferences(prefs);

            if (prefs.length === 0) {
                setError(
                    "No genre preferences set. Please update your profile to set genre preferences."
                );
                setLoading(false);
                return;
            }

            // Sort preferences by score and get top genres
            const topGenres = prefs
                .sort((a, b) => b.preference_score - a.preference_score)
                .slice(0, 3);

            // Fetch books for top genres
            const allBooks: Book[] = [];
            for (const pref of topGenres) {
                const response = await api.get<{ books: Book[] }>(
                    `/books?genre_id=${pref.genre_id}&page_size=10`
                );
                allBooks.push(...response.books);
            }

            // Remove duplicates and shuffle
            const uniqueBooks = Array.from(
                new Map(allBooks.map((book) => [book.id, book])).values()
            );
            const shuffled = uniqueBooks.sort(() => Math.random() - 0.5);

            setBooks(shuffled.slice(0, 20));
        } catch (err: any) {
            setError(
                err.response?.data?.detail || "Failed to load recommendations"
            );
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="catalog-container">
                <div className="catalog-header">
                    <h1>📚 Recommended For You</h1>
                    <p>Discovering books based on your preferences...</p>
                </div>
                <div className="loading">Loading recommendations...</div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="catalog-container">
                <div className="catalog-header">
                    <h1>📚 Recommended For You</h1>
                    <p>Personalized book suggestions just for you</p>
                </div>
                <div
                    className="error-message"
                    style={{
                        textAlign: "center",
                        padding: "2rem",
                        fontSize: "1.1rem",
                    }}
                >
                    {error}
                </div>
                {preferences.length === 0 && (
                    <div style={{ textAlign: "center", marginTop: "1rem" }}>
                        <Link to="/profile" className="btn btn-primary">
                            Set Genre Preferences
                        </Link>
                    </div>
                )}
            </div>
        );
    }

    return (
        <div className="catalog-container">
            <div className="catalog-header">
                <h1>📚 Recommended For You</h1>
                <p
                    style={{
                        fontSize: "1.1rem",
                        color: "#666",
                        marginTop: "0.5rem",
                    }}
                >
                    Based on your preferences:{" "}
                    <strong style={{ color: "#2c3e50" }}>
                        {preferences
                            .slice(0, 3)
                            .map((p) => p.genre_name)
                            .join(", ")}
                    </strong>
                </p>
            </div>

            {books.length === 0 ? (
                <div
                    className="no-results"
                    style={{
                        textAlign: "center",
                        padding: "3rem",
                        fontSize: "1.1rem",
                    }}
                >
                    <p>No books found matching your preferences.</p>
                </div>
            ) : (
                <div className="catalog-content">
                    <div className="results-info">
                        <span className="results-count">
                            Found {books.length} recommended books
                        </span>
                    </div>
                    <div className="books-grid">
                        {books.map((book) => (
                            <div key={book.id} className="book-card">
                                <Link
                                    to={`/books/${book.id}`}
                                    className="book-cover-link"
                                >
                                    <img
                                        src={
                                            book.isbn
                                                ? getBookCoverUrl(book.isbn)
                                                : getPlaceholderCover(
                                                      book.title
                                                  ) || ""
                                        }
                                        alt={book.title}
                                        className="book-cover"
                                        onError={(e) => {
                                            const placeholder =
                                                getPlaceholderCover(book.title);
                                            if (placeholder) {
                                                e.currentTarget.src =
                                                    placeholder;
                                            }
                                        }}
                                    />
                                </Link>
                                <div className="book-info">
                                    <Link
                                        to={`/books/${book.id}`}
                                        className="book-title"
                                    >
                                        {book.title}
                                    </Link>
                                    {book.authors &&
                                        book.authors.length > 0 && (
                                            <p className="book-authors">
                                                {book.authors.join(", ")}
                                            </p>
                                        )}
                                    {book.genres && book.genres.length > 0 && (
                                        <div className="book-genres">
                                            {book.genres
                                                .slice(0, 3)
                                                .map((genre) => (
                                                    <span
                                                        key={genre}
                                                        className="genre-tag"
                                                    >
                                                        {genre}
                                                    </span>
                                                ))}
                                        </div>
                                    )}
                                    <div className="book-meta">
                                        {book.publication_year && (
                                            <span>{book.publication_year}</span>
                                        )}
                                        {book.language && (
                                            <span>{book.language}</span>
                                        )}
                                        {book.page_count && (
                                            <span>{book.page_count} pages</span>
                                        )}
                                    </div>
                                    <div
                                        className={`availability ${
                                            book.available_copies_count &&
                                            book.available_copies_count > 0
                                                ? "available"
                                                : "unavailable"
                                        }`}
                                    >
                                        {book.available_copies_count &&
                                        book.available_copies_count > 0
                                            ? `${book.available_copies_count} available`
                                            : "Not available"}
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
};

export default Recommendations;
