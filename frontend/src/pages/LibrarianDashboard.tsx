import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import { useAuth } from "../contexts/AuthContext";
import { DashboardStats, Loan } from "../types";
import "./Dashboard.css";

type TabType =
    | "overview"
    | "books"
    | "loans"
    | "fines"
    | "reservations"
    | "users";

interface Book {
    id: number;
    title: string;
    isbn?: string;
    authors?: string[];
    total_copies_count?: number;
    available_copies_count?: number;
}

interface Fine {
    id: number;
    user_name: string;
    book_title?: string;
    amount: number;
    reason: string;
    status: string;
    issued_date: string;
}

interface Reservation {
    id: number;
    user_name: string;
    book_title: string;
    reservation_date: string;
    status: string;
}

interface UserDetail {
    id: number;
    full_name: string;
    email: string;
    role: string;
    status: string;
    created_at: string;
}

export function LibrarianDashboard() {
    const { user } = useAuth();
    const [activeTab, setActiveTab] = useState<TabType>("overview");
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [recentLoans, setRecentLoans] = useState<Loan[]>([]);
    const [overdueLoans, setOverdueLoans] = useState<Loan[]>([]);
    const [books, setBooks] = useState<Book[]>([]);
    const [fines, setFines] = useState<Fine[]>([]);
    const [reservations, setReservations] = useState<Reservation[]>([]);
    const [users, setUsers] = useState<UserDetail[]>([]);
    const [loading, setLoading] = useState(true);
    const [message, setMessage] = useState<{
        type: "success" | "error";
        text: string;
    } | null>(null);

    useEffect(() => {
        fetchDashboardData();
    }, [activeTab]);

    const fetchDashboardData = async () => {
        setLoading(true);
        try {
            const statsData = await api.get<DashboardStats>(
                "/analytics/dashboard-stats"
            );
            setStats(statsData);

            if (activeTab === "overview") {
                const [loansData, overdueData] = await Promise.all([
                    api.get<any>("/loans?page=1&page_size=10"),
                    api.get<any>("/loans?overdue=true&page=1&page_size=10"),
                ]);
                setRecentLoans(
                    Array.isArray(loansData) ? loansData : loansData.loans || []
                );
                setOverdueLoans(
                    Array.isArray(overdueData)
                        ? overdueData
                        : overdueData.loans || []
                );
            }

            if (activeTab === "books") {
                const booksData = await api.get<any>(
                    "/books?page=1&page_size=50"
                );
                setBooks(
                    Array.isArray(booksData) ? booksData : booksData.books || []
                );
            }

            if (activeTab === "loans") {
                const loansData = await api.get<any>(
                    "/loans?page=1&page_size=50"
                );
                setRecentLoans(
                    Array.isArray(loansData) ? loansData : loansData.loans || []
                );
            }

            if (activeTab === "fines") {
                const finesData = await api.get<any>(
                    "/fines?page=1&page_size=50"
                );
                setFines(
                    Array.isArray(finesData) ? finesData : finesData.fines || []
                );
            }

            if (activeTab === "reservations") {
                const reservationsData = await api.get<any>(
                    "/reservations?page=1&page_size=50"
                );
                setReservations(
                    Array.isArray(reservationsData)
                        ? reservationsData
                        : reservationsData.reservations || []
                );
            }

            if (activeTab === "users") {
                const usersData = await api.get<any>(
                    "/users?page=1&page_size=50"
                );
                setUsers(
                    Array.isArray(usersData) ? usersData : usersData.users || []
                );
            }
        } catch (err) {
            console.error("Failed to fetch dashboard data:", err);
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString();
    };

    const handlePayFine = async (fineId: number) => {
        try {
            await api.put(`/fines/${fineId}/pay`, {});
            setMessage({ type: "success", text: "Fine marked as paid" });
            fetchDashboardData();
        } catch (err: any) {
            setMessage({
                type: "error",
                text:
                    err.response?.data?.detail || "Failed to mark fine as paid",
            });
        }
    };

    const handleWaiveFine = async (fineId: number) => {
        try {
            await api.put(`/fines/${fineId}/waive`, {});
            setMessage({ type: "success", text: "Fine waived successfully" });
            fetchDashboardData();
        } catch (err: any) {
            setMessage({
                type: "error",
                text: err.response?.data?.detail || "Failed to waive fine",
            });
        }
    };

    const handleCancelReservation = async (reservationId: number) => {
        try {
            await api.put(`/reservations/${reservationId}/cancel`, {});
            setMessage({ type: "success", text: "Reservation cancelled" });
            fetchDashboardData();
        } catch (err: any) {
            setMessage({
                type: "error",
                text:
                    err.response?.data?.detail ||
                    "Failed to cancel reservation",
            });
        }
    };

    const handleFulfillReservation = async (reservationId: number) => {
        try {
            await api.put(`/reservations/${reservationId}/fulfill`, {});
            setMessage({ type: "success", text: "Reservation fulfilled" });
            fetchDashboardData();
        } catch (err: any) {
            setMessage({
                type: "error",
                text:
                    err.response?.data?.detail ||
                    "Failed to fulfill reservation",
            });
        }
    };

    const handleDeleteBook = async (bookId: number) => {
        if (
            !confirm(
                "Are you sure you want to delete this book? This will also delete all its copies."
            )
        ) {
            return;
        }
        try {
            await api.delete(`/books/${bookId}`);
            setMessage({ type: "success", text: "Book deleted successfully" });
            fetchDashboardData();
        } catch (err: any) {
            setMessage({
                type: "error",
                text: err.response?.data?.detail || "Failed to delete book",
            });
        }
    };

    const handleUpdateUserStatus = async (
        userId: number,
        newStatus: string
    ) => {
        try {
            await api.put(`/users/${userId}/status`, { status: newStatus });
            setMessage({
                type: "success",
                text: "User status updated successfully",
            });
            fetchDashboardData();
        } catch (err: any) {
            setMessage({
                type: "error",
                text: err.response?.data?.detail || "Failed to update status",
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

    return (
        <div className="container">
            <div className="dashboard-header">
                <h1>📚 Librarian Dashboard</h1>
                <p>Manage library operations and inventory</p>
                {user && (
                    <p style={{ fontSize: "0.875rem", color: "#888" }}>
                        Logged in as: {user.full_name} ({user.email})
                    </p>
                )}
            </div>

            {/* Message Display */}
            {message && (
                <div
                    className={`alert alert-${message.type}`}
                    style={{ marginBottom: "1rem" }}
                >
                    {message.text}
                    <button
                        onClick={() => setMessage(null)}
                        style={{
                            float: "right",
                            background: "none",
                            border: "none",
                            fontSize: "1.2rem",
                            cursor: "pointer",
                        }}
                    >
                        ×
                    </button>
                </div>
            )}

            {/* Tab Navigation */}
            <div
                className="tabs"
                style={{
                    marginBottom: "2rem",
                    borderBottom: "2px solid #e0e0e0",
                    display: "flex",
                    gap: "0.5rem",
                }}
            >
                <button
                    className={`tab-button ${
                        activeTab === "overview" ? "active" : ""
                    }`}
                    onClick={() => setActiveTab("overview")}
                    style={{
                        padding: "0.75rem 1.5rem",
                        border: "none",
                        background:
                            activeTab === "overview"
                                ? "#2c3e50"
                                : "transparent",
                        color: activeTab === "overview" ? "white" : "#666",
                        cursor: "pointer",
                        fontWeight: "600",
                        borderRadius: "4px 4px 0 0",
                    }}
                >
                    📊 Overview
                </button>
                <button
                    className={`tab-button ${
                        activeTab === "books" ? "active" : ""
                    }`}
                    onClick={() => setActiveTab("books")}
                    style={{
                        padding: "0.75rem 1.5rem",
                        border: "none",
                        background:
                            activeTab === "books" ? "#2c3e50" : "transparent",
                        color: activeTab === "books" ? "white" : "#666",
                        cursor: "pointer",
                        fontWeight: "600",
                        borderRadius: "4px 4px 0 0",
                    }}
                >
                    📚 Books
                </button>
                <button
                    className={`tab-button ${
                        activeTab === "loans" ? "active" : ""
                    }`}
                    onClick={() => setActiveTab("loans")}
                    style={{
                        padding: "0.75rem 1.5rem",
                        border: "none",
                        background:
                            activeTab === "loans" ? "#2c3e50" : "transparent",
                        color: activeTab === "loans" ? "white" : "#666",
                        cursor: "pointer",
                        fontWeight: "600",
                        borderRadius: "4px 4px 0 0",
                    }}
                >
                    📖 Loans
                </button>
                <button
                    className={`tab-button ${
                        activeTab === "fines" ? "active" : ""
                    }`}
                    onClick={() => setActiveTab("fines")}
                    style={{
                        padding: "0.75rem 1.5rem",
                        border: "none",
                        background:
                            activeTab === "fines" ? "#2c3e50" : "transparent",
                        color: activeTab === "fines" ? "white" : "#666",
                        cursor: "pointer",
                        fontWeight: "600",
                        borderRadius: "4px 4px 0 0",
                    }}
                >
                    💰 Fines
                </button>
                <button
                    className={`tab-button ${
                        activeTab === "reservations" ? "active" : ""
                    }`}
                    onClick={() => setActiveTab("reservations")}
                    style={{
                        padding: "0.75rem 1.5rem",
                        border: "none",
                        background:
                            activeTab === "reservations"
                                ? "#2c3e50"
                                : "transparent",
                        color: activeTab === "reservations" ? "white" : "#666",
                        cursor: "pointer",
                        fontWeight: "600",
                        borderRadius: "4px 4px 0 0",
                    }}
                >
                    🔖 Reservations
                </button>
                <button
                    className={`tab-button ${
                        activeTab === "users" ? "active" : ""
                    }`}
                    onClick={() => setActiveTab("users")}
                    style={{
                        padding: "0.75rem 1.5rem",
                        border: "none",
                        background:
                            activeTab === "users" ? "#2c3e50" : "transparent",
                        color: activeTab === "users" ? "white" : "#666",
                        cursor: "pointer",
                        fontWeight: "600",
                        borderRadius: "4px 4px 0 0",
                    }}
                >
                    👥 Members
                </button>
            </div>

            {/* Overview Tab */}
            {activeTab === "overview" && stats && (
                <>
                    <div className="stats-grid">
                        <div className="stat-card card">
                            <div className="stat-icon">📚</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.total_books || 0}
                                </div>
                                <div className="stat-label">Total Books</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">📖</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.available_copies || 0}
                                </div>
                                <div className="stat-label">
                                    Available Copies
                                </div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">👥</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.active_members || 0}
                                </div>
                                <div className="stat-label">Active Members</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">⏰</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.overdue_items || 0}
                                </div>
                                <div className="stat-label">Overdue Items</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">🔄</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.total_loans_today || 0}
                                </div>
                                <div className="stat-label">Loans Today</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">✅</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.total_returns_today || 0}
                                </div>
                                <div className="stat-label">Returns Today</div>
                            </div>
                        </div>
                    </div>

                    {/* Quick Actions */}
                    <div className="dashboard-section">
                        <h2>Quick Actions</h2>
                        <div
                            style={{
                                display: "grid",
                                gridTemplateColumns:
                                    "repeat(auto-fit, minmax(200px, 1fr))",
                                gap: "1rem",
                            }}
                        >
                            <Link
                                to="/catalog"
                                className="btn btn-primary"
                                style={{ textAlign: "center", padding: "1rem" }}
                            >
                                📚 Browse Catalog
                            </Link>
                            <Link
                                to="/catalog"
                                className="btn btn-primary"
                                style={{ textAlign: "center", padding: "1rem" }}
                            >
                                ➕ Add New Book
                            </Link>
                            <button
                                onClick={() => setActiveTab("loans")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                📖 Manage Loans
                            </button>
                            <button
                                onClick={() => setActiveTab("fines")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                💰 Process Fines
                            </button>
                            <button
                                onClick={() => setActiveTab("reservations")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                🔖 Handle Reservations
                            </button>
                            <button
                                onClick={() => setActiveTab("users")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                👥 View Members
                            </button>
                        </div>
                    </div>

                    {/* Overdue Loans Alert */}
                    {overdueLoans.length > 0 && (
                        <div className="dashboard-section">
                            <h2>⚠️ Overdue Loans ({overdueLoans.length})</h2>
                            <div className="data-table card alert-danger">
                                <table>
                                    <thead>
                                        <tr>
                                            <th>Member</th>
                                            <th>Book Title</th>
                                            <th>Copy #</th>
                                            <th>Due Date</th>
                                            <th>Days Overdue</th>
                                            <th>Fine Amount</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {overdueLoans.map((loan) => (
                                            <tr key={loan.id}>
                                                <td>{loan.user_name}</td>
                                                <td>{loan.book_title}</td>
                                                <td>#{loan.copy_number}</td>
                                                <td className="overdue-date">
                                                    {formatDate(loan.due_date)}
                                                </td>
                                                <td>
                                                    <span className="badge badge-danger">
                                                        {loan.days_overdue} days
                                                    </span>
                                                </td>
                                                <td className="fine-amount">
                                                    $
                                                    {loan.fine_amount?.toFixed(
                                                        2
                                                    ) || "0.00"}
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    )}

                    {/* Recent Loans */}
                    <div className="dashboard-section">
                        <h2>Recent Loans</h2>
                        {recentLoans.length > 0 ? (
                            <div className="data-table card">
                                <table>
                                    <thead>
                                        <tr>
                                            <th>Member</th>
                                            <th>Book Title</th>
                                            <th>Copy #</th>
                                            <th>Checkout Date</th>
                                            <th>Due Date</th>
                                            <th>Status</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {recentLoans
                                            .slice(0, 10)
                                            .map((loan) => (
                                                <tr key={loan.id}>
                                                    <td>{loan.user_name}</td>
                                                    <td>{loan.book_title}</td>
                                                    <td>#{loan.copy_number}</td>
                                                    <td>
                                                        {formatDate(
                                                            loan.checkout_date
                                                        )}
                                                    </td>
                                                    <td
                                                        className={
                                                            loan.is_overdue
                                                                ? "overdue-date"
                                                                : ""
                                                        }
                                                    >
                                                        {formatDate(
                                                            loan.due_date
                                                        )}
                                                    </td>
                                                    <td>
                                                        <span
                                                            className={`badge badge-${
                                                                loan.is_overdue
                                                                    ? "danger"
                                                                    : loan.status ===
                                                                      "returned"
                                                                    ? "success"
                                                                    : "primary"
                                                            }`}
                                                        >
                                                            {loan.status}
                                                        </span>
                                                    </td>
                                                </tr>
                                            ))}
                                    </tbody>
                                </table>
                            </div>
                        ) : (
                            <div className="empty-state card">
                                <p>No recent loan activity.</p>
                            </div>
                        )}
                    </div>
                </>
            )}

            {activeTab === "books" && (
                <div className="dashboard-section">
                    <div
                        style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            marginBottom: "1rem",
                        }}
                    >
                        <h2>Book Catalog</h2>
                        <Link to="/catalog" className="btn btn-primary">
                            ➕ Add New Book
                        </Link>
                    </div>
                    {books.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Title</th>
                                        <th>ISBN</th>
                                        <th>Authors</th>
                                        <th>Copies (Available/Total)</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {books.map((book) => (
                                        <tr key={book.id}>
                                            <td>{book.title}</td>
                                            <td>{book.isbn || "N/A"}</td>
                                            <td>
                                                {book.authors?.join(", ") ||
                                                    "Unknown"}
                                            </td>
                                            <td>
                                                <span
                                                    className={
                                                        book.available_copies_count ===
                                                        0
                                                            ? "badge badge-danger"
                                                            : "badge badge-success"
                                                    }
                                                >
                                                    {book.available_copies_count ||
                                                        0}{" "}
                                                    /{" "}
                                                    {book.total_copies_count ||
                                                        0}
                                                </span>
                                            </td>
                                            <td>
                                                <Link
                                                    to={`/books/${book.id}`}
                                                    className="btn btn-sm btn-secondary"
                                                    style={{
                                                        marginRight: "0.5rem",
                                                    }}
                                                >
                                                    View
                                                </Link>
                                                <button
                                                    onClick={() =>
                                                        handleDeleteBook(
                                                            book.id
                                                        )
                                                    }
                                                    className="btn btn-sm btn-danger"
                                                >
                                                    Delete
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    ) : (
                        <div className="empty-state card">
                            <p>No books in catalog.</p>
                        </div>
                    )}
                </div>
            )}

            {activeTab === "loans" && (
                <div className="dashboard-section">
                    <h2>Active Loans</h2>
                    {recentLoans.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Member</th>
                                        <th>Book Title</th>
                                        <th>Copy #</th>
                                        <th>Checkout Date</th>
                                        <th>Due Date</th>
                                        <th>Status</th>
                                        <th>Fine</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {recentLoans.map((loan) => (
                                        <tr key={loan.id}>
                                            <td>{loan.user_name}</td>
                                            <td>{loan.book_title}</td>
                                            <td>#{loan.copy_number}</td>
                                            <td>
                                                {formatDate(loan.checkout_date)}
                                            </td>
                                            <td
                                                className={
                                                    loan.is_overdue
                                                        ? "overdue-date"
                                                        : ""
                                                }
                                            >
                                                {formatDate(loan.due_date)}
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge badge-${
                                                        loan.is_overdue
                                                            ? "danger"
                                                            : loan.status ===
                                                              "returned"
                                                            ? "success"
                                                            : "primary"
                                                    }`}
                                                >
                                                    {loan.status}
                                                </span>
                                            </td>
                                            <td className="fine-amount">
                                                $
                                                {loan.fine_amount?.toFixed(2) ||
                                                    "0.00"}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    ) : (
                        <div className="empty-state card">
                            <p>No active loans.</p>
                        </div>
                    )}
                </div>
            )}

            {activeTab === "fines" && (
                <div className="dashboard-section">
                    <h2>Outstanding Fines</h2>
                    {fines.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Member</th>
                                        <th>Book</th>
                                        <th>Amount</th>
                                        <th>Reason</th>
                                        <th>Issued Date</th>
                                        <th>Status</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {fines.map((fine) => (
                                        <tr key={fine.id}>
                                            <td>{fine.user_name}</td>
                                            <td>{fine.book_title || "N/A"}</td>
                                            <td className="fine-amount">
                                                ${fine.amount.toFixed(2)}
                                            </td>
                                            <td>{fine.reason}</td>
                                            <td>
                                                {formatDate(fine.issued_date)}
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge badge-${
                                                        fine.status === "paid"
                                                            ? "success"
                                                            : fine.status ===
                                                              "waived"
                                                            ? "secondary"
                                                            : "danger"
                                                    }`}
                                                >
                                                    {fine.status}
                                                </span>
                                            </td>
                                            <td>
                                                {fine.status === "unpaid" && (
                                                    <>
                                                        <button
                                                            onClick={() =>
                                                                handlePayFine(
                                                                    fine.id
                                                                )
                                                            }
                                                            className="btn btn-sm btn-success"
                                                            style={{
                                                                marginRight:
                                                                    "0.5rem",
                                                            }}
                                                        >
                                                            Pay
                                                        </button>
                                                        <button
                                                            onClick={() =>
                                                                handleWaiveFine(
                                                                    fine.id
                                                                )
                                                            }
                                                            className="btn btn-sm btn-secondary"
                                                        >
                                                            Waive
                                                        </button>
                                                    </>
                                                )}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    ) : (
                        <div className="empty-state card">
                            <p>No outstanding fines.</p>
                        </div>
                    )}
                </div>
            )}

            {activeTab === "reservations" && (
                <div className="dashboard-section">
                    <h2>Active Reservations</h2>
                    {reservations.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Member</th>
                                        <th>Book Title</th>
                                        <th>Reserved Date</th>
                                        <th>Status</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {reservations.map((reservation) => (
                                        <tr key={reservation.id}>
                                            <td>{reservation.user_name}</td>
                                            <td>{reservation.book_title}</td>
                                            <td>
                                                {formatDate(
                                                    reservation.reservation_date
                                                )}
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge badge-${
                                                        reservation.status ===
                                                        "fulfilled"
                                                            ? "success"
                                                            : reservation.status ===
                                                              "cancelled"
                                                            ? "secondary"
                                                            : "primary"
                                                    }`}
                                                >
                                                    {reservation.status}
                                                </span>
                                            </td>
                                            <td>
                                                {reservation.status ===
                                                    "active" && (
                                                    <>
                                                        <button
                                                            onClick={() =>
                                                                handleFulfillReservation(
                                                                    reservation.id
                                                                )
                                                            }
                                                            className="btn btn-sm btn-success"
                                                            style={{
                                                                marginRight:
                                                                    "0.5rem",
                                                            }}
                                                        >
                                                            Fulfill
                                                        </button>
                                                        <button
                                                            onClick={() =>
                                                                handleCancelReservation(
                                                                    reservation.id
                                                                )
                                                            }
                                                            className="btn btn-sm btn-danger"
                                                        >
                                                            Cancel
                                                        </button>
                                                    </>
                                                )}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    ) : (
                        <div className="empty-state card">
                            <p>No active reservations.</p>
                        </div>
                    )}
                </div>
            )}

            {activeTab === "users" && (
                <div className="dashboard-section">
                    <h2>Library Members</h2>
                    {users.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Name</th>
                                        <th>Email</th>
                                        <th>Role</th>
                                        <th>Status</th>
                                        <th>Member Since</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {users.map((u) => (
                                        <tr key={u.id}>
                                            <td>{u.full_name}</td>
                                            <td>{u.email}</td>
                                            <td>
                                                <span
                                                    className={`badge badge-${
                                                        u.role === "admin"
                                                            ? "danger"
                                                            : u.role ===
                                                              "librarian"
                                                            ? "primary"
                                                            : "secondary"
                                                    }`}
                                                >
                                                    {u.role}
                                                </span>
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge badge-${
                                                        u.status === "active"
                                                            ? "success"
                                                            : "secondary"
                                                    }`}
                                                >
                                                    {u.status}
                                                </span>
                                            </td>
                                            <td>{formatDate(u.created_at)}</td>
                                            <td>
                                                {u.status === "active" ? (
                                                    <button
                                                        onClick={() =>
                                                            handleUpdateUserStatus(
                                                                u.id,
                                                                "inactive"
                                                            )
                                                        }
                                                        className="btn btn-sm btn-danger"
                                                    >
                                                        Suspend
                                                    </button>
                                                ) : (
                                                    <button
                                                        onClick={() =>
                                                            handleUpdateUserStatus(
                                                                u.id,
                                                                "active"
                                                            )
                                                        }
                                                        className="btn btn-sm btn-success"
                                                    >
                                                        Activate
                                                    </button>
                                                )}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    ) : (
                        <div className="empty-state card">
                            <p>No members found.</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}
