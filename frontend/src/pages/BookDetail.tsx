/**
 * Book detail page showing book information and actions.
 */
import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import { api } from "../services/api";
import { useAuth } from "../contexts/AuthContext";
import { BookDetail as BookDetailType } from "../types";
import { getBookCoverUrl, getPlaceholderCover } from "../utils/bookCover";
import "./BookDetail.css";

export function BookDetail() {
    const { id } = useParams<{ id: string }>();
    const { user } = useAuth();
    const [book, setBook] = useState<BookDetailType | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [actionMessage, setActionMessage] = useState({ type: "", text: "" });

    useEffect(() => {
        if (id) {
            fetchBook();
        }
    }, [id]);

    const fetchBook = async () => {
        setLoading(true);
        setError("");

        try {
            const data = await api.get<BookDetailType>(`/books/${id}`, false);
            setBook(data);
        } catch (err) {
            setError("Failed to load book details. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    const handleReserve = async () => {
        if (!user) {
            setActionMessage({
                type: "error",
                text: "Please sign in to reserve books.",
            });
            return;
        }

        try {
            await api.post("/reservations", { book_id: Number(id) });
            setActionMessage({
                type: "success",
                text: "Book reserved successfully!",
            });
            fetchBook(); // Refresh data
        } catch (err) {
            setActionMessage({
                type: "error",
                text:
                    err instanceof Error
                        ? err.message
                        : "Failed to reserve book.",
            });
        }
    };

    const handleBorrow = async (copyId: number) => {
        if (!user) {
            setActionMessage({
                type: "error",
                text: "Please sign in to borrow books.",
            });
            return;
        }

        try {
            await api.post("/loans", { copy_id: copyId });
            setActionMessage({
                type: "success",
                text: "Book borrowed successfully! Check your dashboard for due date.",
            });
            fetchBook(); // Refresh to show updated copy status
        } catch (err: any) {
            setActionMessage({
                type: "error",
                text: err.response?.data?.detail || "Failed to borrow book.",
            });
        }
    };

    if (loading) {
        return (
            <div className="container">
                <div className="loading-container">
                    <div className="spinner"></div>
                </div>
            </div>
        );
    }

    if (error || !book) {
        return (
            <div className="container">
                <div className="alert alert-error">
                    {error || "Book not found"}
                </div>
                <Link to="/catalog" className="btn btn-secondary">
                    Back to Catalog
                </Link>
            </div>
        );
    }

    return (
        <div className="container">
            <div className="book-detail-container">
                <div className="book-detail-sidebar">
                    <div className="book-detail-cover">
                        <img
                            src={
                                getBookCoverUrl(book.isbn, "L") ||
                                getPlaceholderCover(book.title)
                            }
                            alt={book.title}
                            onError={(e) => {
                                e.currentTarget.src = getPlaceholderCover(
                                    book.title
                                );
                            }}
                        />
                    </div>

                    <div className="book-detail-actions">
                        {book.available_copies_count > 0 ? (
                            <>
                                <span className="availability-badge badge badge-success">
                                    {book.available_copies_count} copies
                                    available
                                </span>
                                {user && user.role === "member" && (
                                    <button
                                        onClick={handleReserve}
                                        className="btn btn-primary w-full"
                                    >
                                        Reserve This Book
                                    </button>
                                )}
                            </>
                        ) : (
                            <>
                                <span className="availability-badge badge badge-danger">
                                    No copies available
                                </span>
                                {user && user.role === "member" && (
                                    <button
                                        onClick={handleReserve}
                                        className="btn btn-secondary w-full"
                                    >
                                        Join Waitlist
                                    </button>
                                )}
                            </>
                        )}

                        {!user && (
                            <Link
                                to="/login"
                                className="btn btn-primary w-full"
                            >
                                Sign in to Borrow
                            </Link>
                        )}
                    </div>

                    {actionMessage.text && (
                        <div className={`alert alert-${actionMessage.type}`}>
                            {actionMessage.text}
                        </div>
                    )}
                </div>

                <div className="book-detail-content">
                    <div className="book-detail-header">
                        <h1>{book.title}</h1>
                        {book.authors && book.authors.length > 0 && (
                            <p className="book-detail-authors">
                                by {book.authors.map((a) => a.name).join(", ")}
                            </p>
                        )}
                    </div>

                    <div className="book-detail-meta">
                        {book.genres && book.genres.length > 0 && (
                            <div className="meta-item">
                                <span className="meta-label">Genres:</span>
                                <div className="meta-badges">
                                    {book.genres.map((genre) => (
                                        <span
                                            key={genre.id}
                                            className="badge badge-primary"
                                        >
                                            {genre.name}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        )}

                        {book.isbn && (
                            <div className="meta-item">
                                <span className="meta-label">ISBN:</span>
                                <span className="meta-value">{book.isbn}</span>
                            </div>
                        )}

                        {book.publisher && (
                            <div className="meta-item">
                                <span className="meta-label">Publisher:</span>
                                <span className="meta-value">
                                    {book.publisher}
                                </span>
                            </div>
                        )}

                        {book.publication_year && (
                            <div className="meta-item">
                                <span className="meta-label">Published:</span>
                                <span className="meta-value">
                                    {book.publication_year}
                                </span>
                            </div>
                        )}

                        {book.language && (
                            <div className="meta-item">
                                <span className="meta-label">Language:</span>
                                <span className="meta-value">
                                    {book.language}
                                </span>
                            </div>
                        )}

                        {book.page_count && (
                            <div className="meta-item">
                                <span className="meta-label">Pages:</span>
                                <span className="meta-value">
                                    {book.page_count}
                                </span>
                            </div>
                        )}
                    </div>

                    {book.description && (
                        <div className="book-detail-description">
                            <h3>Description</h3>
                            <p>{book.description}</p>
                        </div>
                    )}

                    {book.copies && book.copies.length > 0 && (
                        <div className="book-detail-copies">
                            <h3>
                                Available Copies ({book.total_copies_count})
                            </h3>
                            <div className="copies-grid">
                                {book.copies.map((copy) => (
                                    <div
                                        key={copy.id}
                                        className="copy-card glass-light"
                                    >
                                        <div className="copy-header">
                                            <span className="copy-number">
                                                #{copy.copy_number}
                                            </span>
                                            <span
                                                className={`badge badge-${
                                                    copy.status === "available"
                                                        ? "success"
                                                        : "secondary"
                                                }`}
                                            >
                                                {copy.status}
                                            </span>
                                        </div>
                                        <div className="copy-details">
                                            <div className="copy-detail-item">
                                                <span className="copy-label">
                                                    Condition:
                                                </span>
                                                <span className="copy-value">
                                                    {copy.condition}
                                                </span>
                                            </div>
                                            {copy.location && (
                                                <div className="copy-detail-item">
                                                    <span className="copy-label">
                                                        Location:
                                                    </span>
                                                    <span className="copy-value">
                                                        {copy.location}
                                                    </span>
                                                </div>
                                            )}
                                        </div>
                                        {user &&
                                            user.role === "member" &&
                                            copy.status === "available" && (
                                                <button
                                                    onClick={() =>
                                                        handleBorrow(copy.id)
                                                    }
                                                    className="btn btn-primary btn-sm mt-2"
                                                >
                                                    Borrow This Copy
                                                </button>
                                            )}
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
