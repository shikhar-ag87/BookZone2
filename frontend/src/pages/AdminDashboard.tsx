/**
 * Admin dashboard for complete library system management.
 */
import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import { DashboardStats, UserDetail } from "../types";
import "./Dashboard.css";

type TabType =
    | "overview"
    | "users"
    | "books"
    | "loans"
    | "fines"
    | "reservations"
    | "settings";

interface Book {
    id: number;
    title: string;
    isbn?: string;
    authors?: string[];
    total_copies_count?: number;
    available_copies_count?: number;
}

interface Loan {
    id: number;
    user_name: string;
    book_title: string;
    checkout_date: string;
    due_date: string;
    status: string;
    is_overdue?: boolean;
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

export function AdminDashboard() {
    const [activeTab, setActiveTab] = useState<TabType>("overview");
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [users, setUsers] = useState<UserDetail[]>([]);
    const [books, setBooks] = useState<Book[]>([]);
    const [loans, setLoans] = useState<Loan[]>([]);
    const [fines, setFines] = useState<Fine[]>([]);
    const [reservations, setReservations] = useState<Reservation[]>([]);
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

            if (activeTab === "overview" || activeTab === "users") {
                const usersData = await api.get<any>(
                    "/users?page=1&page_size=20"
                );
                setUsers(
                    Array.isArray(usersData) ? usersData : usersData.users || []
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
                setLoans(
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
        } catch (err) {
            console.error("Failed to fetch dashboard data:", err);
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString();
    };

    const getRoleBadgeClass = (role: string) => {
        switch (role) {
            case "admin":
                return "badge-danger";
            case "librarian":
                return "badge-warning";
            default:
                return "badge-primary";
        }
    };

    const getStatusBadgeClass = (status: string) => {
        return status === "active" ? "badge-success" : "badge-secondary";
    };

    const handleUpdateUserRole = async (userId: number, newRole: string) => {
        try {
            await api.put(`/users/${userId}/role`, { role: newRole });
            setMessage({
                type: "success",
                text: "User role updated successfully",
            });
            fetchDashboardData();
        } catch (err: any) {
            setMessage({
                type: "error",
                text: err.response?.data?.detail || "Failed to update role",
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
                <h1>🔧 Admin Control Panel</h1>
                <p>Complete library management system</p>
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
                    👥 Users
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
                                    {stats.total_copies || 0}
                                </div>
                                <div className="stat-label">Total Copies</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">✅</div>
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
                                    {stats.total_members || 0}
                                </div>
                                <div className="stat-label">Total Members</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">🟢</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.active_members || 0}
                                </div>
                                <div className="stat-label">Active Members</div>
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
                            <div className="stat-icon">↩️</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.total_returns_today || 0}
                                </div>
                                <div className="stat-label">Returns Today</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">⚠️</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.overdue_items || 0}
                                </div>
                                <div className="stat-label">Overdue Items</div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">🔖</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    {stats.pending_reservations || 0}
                                </div>
                                <div className="stat-label">
                                    Pending Reservations
                                </div>
                            </div>
                        </div>

                        <div className="stat-card card">
                            <div className="stat-icon">💰</div>
                            <div className="stat-content">
                                <div className="stat-value">
                                    $
                                    {stats.total_fines_collected?.toFixed(2) ||
                                        "0.00"}
                                </div>
                                <div className="stat-label">
                                    Fines Collected
                                </div>
                            </div>
                        </div>
                    </div>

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
                                onClick={() => setActiveTab("users")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                👥 Manage Users
                            </button>
                            <button
                                onClick={() => setActiveTab("loans")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                📖 View All Loans
                            </button>
                            <button
                                onClick={() => setActiveTab("fines")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                💰 Manage Fines
                            </button>
                            <button
                                onClick={() => setActiveTab("reservations")}
                                className="btn btn-secondary"
                                style={{ padding: "1rem" }}
                            >
                                🔖 View Reservations
                            </button>
                        </div>
                    </div>
                </>
            )}

            {/* Users Tab */}
            {activeTab === "users" && (
                <div className="dashboard-section">
                    <div
                        style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            marginBottom: "1rem",
                        }}
                    >
                        <h2>👥 User Management</h2>
                        <span className="badge badge-info">
                            {users.length} users
                        </span>
                    </div>
                    {users.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>ID</th>
                                        <th>Name</th>
                                        <th>Email</th>
                                        <th>Role</th>
                                        <th>Status</th>
                                        <th>Created</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {users.map((user) => (
                                        <tr key={user.id}>
                                            <td>{user.id}</td>
                                            <td>{user.full_name}</td>
                                            <td>{user.email}</td>
                                            <td>
                                                <select
                                                    value={user.role}
                                                    onChange={(e) =>
                                                        handleUpdateUserRole(
                                                            user.id,
                                                            e.target.value
                                                        )
                                                    }
                                                    className={`badge ${getRoleBadgeClass(
                                                        user.role
                                                    )}`}
                                                    style={{
                                                        border: "none",
                                                        fontWeight: "600",
                                                    }}
                                                >
                                                    <option value="member">
                                                        member
                                                    </option>
                                                    <option value="librarian">
                                                        librarian
                                                    </option>
                                                    <option value="admin">
                                                        admin
                                                    </option>
                                                </select>
                                            </td>
                                            <td>
                                                <select
                                                    value={user.status}
                                                    onChange={(e) =>
                                                        handleUpdateUserStatus(
                                                            user.id,
                                                            e.target.value
                                                        )
                                                    }
                                                    className={`badge ${getStatusBadgeClass(
                                                        user.status
                                                    )}`}
                                                    style={{
                                                        border: "none",
                                                        fontWeight: "600",
                                                    }}
                                                >
                                                    <option value="active">
                                                        active
                                                    </option>
                                                    <option value="inactive">
                                                        inactive
                                                    </option>
                                                </select>
                                            </td>
                                            <td>
                                                {formatDate(user.created_at)}
                                            </td>
                                            <td>
                                                <Link
                                                    to={`/profile`}
                                                    className="btn btn-sm btn-secondary"
                                                >
                                                    View
                                                </Link>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    ) : (
                        <div className="empty-state card">
                            <p>No users found.</p>
                        </div>
                    )}
                </div>
            )}

            {/* Books Tab */}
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
                        <h2>📚 Book Management</h2>
                        <Link to="/catalog" className="btn btn-primary">
                            + Add New Book
                        </Link>
                    </div>
                    {books.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>ID</th>
                                        <th>Title</th>
                                        <th>ISBN</th>
                                        <th>Authors</th>
                                        <th>Copies</th>
                                        <th>Available</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {books.map((book) => (
                                        <tr key={book.id}>
                                            <td>{book.id}</td>
                                            <td>
                                                <Link
                                                    to={`/books/${book.id}`}
                                                    className="book-link"
                                                >
                                                    {book.title}
                                                </Link>
                                            </td>
                                            <td>{book.isbn || "N/A"}</td>
                                            <td>
                                                {book.authors?.join(", ") ||
                                                    "Unknown"}
                                            </td>
                                            <td>
                                                {book.total_copies_count || 0}
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge ${
                                                        (book.available_copies_count ||
                                                            0) > 0
                                                            ? "badge-success"
                                                            : "badge-danger"
                                                    }`}
                                                >
                                                    {book.available_copies_count ||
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
                                                    Edit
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
                            <p>No books found.</p>
                        </div>
                    )}
                </div>
            )}

            {/* Loans Tab */}
            {activeTab === "loans" && (
                <div className="dashboard-section">
                    <div
                        style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            marginBottom: "1rem",
                        }}
                    >
                        <h2>📖 Loan Management</h2>
                        <span className="badge badge-info">
                            {loans.length} active loans
                        </span>
                    </div>
                    {loans.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>ID</th>
                                        <th>Member</th>
                                        <th>Book</th>
                                        <th>Checkout Date</th>
                                        <th>Due Date</th>
                                        <th>Status</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {loans.map((loan) => (
                                        <tr
                                            key={loan.id}
                                            className={
                                                loan.is_overdue
                                                    ? "alert-danger"
                                                    : ""
                                            }
                                        >
                                            <td>{loan.id}</td>
                                            <td>{loan.user_name}</td>
                                            <td>{loan.book_title}</td>
                                            <td>
                                                {formatDate(loan.checkout_date)}
                                            </td>
                                            <td>{formatDate(loan.due_date)}</td>
                                            <td>
                                                <span
                                                    className={`badge ${
                                                        loan.status === "active"
                                                            ? loan.is_overdue
                                                                ? "badge-danger"
                                                                : "badge-success"
                                                            : "badge-secondary"
                                                    }`}
                                                >
                                                    {loan.is_overdue
                                                        ? "OVERDUE"
                                                        : loan.status}
                                                </span>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    ) : (
                        <div className="empty-state card">
                            <p>No loans found.</p>
                        </div>
                    )}
                </div>
            )}

            {/* Fines Tab */}
            {activeTab === "fines" && (
                <div className="dashboard-section">
                    <div
                        style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            marginBottom: "1rem",
                        }}
                    >
                        <h2>💰 Fine Management</h2>
                        <span className="badge badge-warning">
                            $
                            {fines
                                .reduce(
                                    (sum, f) =>
                                        sum +
                                        (f.status === "unpaid" ? f.amount : 0),
                                    0
                                )
                                .toFixed(2)}{" "}
                            unpaid
                        </span>
                    </div>
                    {fines.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>ID</th>
                                        <th>Member</th>
                                        <th>Book</th>
                                        <th>Amount</th>
                                        <th>Reason</th>
                                        <th>Issued</th>
                                        <th>Status</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {fines.map((fine) => (
                                        <tr key={fine.id}>
                                            <td>{fine.id}</td>
                                            <td>{fine.user_name}</td>
                                            <td>{fine.book_title || "N/A"}</td>
                                            <td>
                                                <strong>
                                                    ${fine.amount.toFixed(2)}
                                                </strong>
                                            </td>
                                            <td>{fine.reason}</td>
                                            <td>
                                                {formatDate(fine.issued_date)}
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge ${
                                                        fine.status === "unpaid"
                                                            ? "badge-danger"
                                                            : fine.status ===
                                                              "paid"
                                                            ? "badge-success"
                                                            : "badge-secondary"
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
                                                            Mark Paid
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
                            <p>No fines found.</p>
                        </div>
                    )}
                </div>
            )}

            {/* Reservations Tab */}
            {activeTab === "reservations" && (
                <div className="dashboard-section">
                    <div
                        style={{
                            display: "flex",
                            justifyContent: "space-between",
                            alignItems: "center",
                            marginBottom: "1rem",
                        }}
                    >
                        <h2>🔖 Reservation Management</h2>
                        <span className="badge badge-info">
                            {
                                reservations.filter(
                                    (r) => r.status === "active"
                                ).length
                            }{" "}
                            active
                        </span>
                    </div>
                    {reservations.length > 0 ? (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>ID</th>
                                        <th>Member</th>
                                        <th>Book</th>
                                        <th>Reserved On</th>
                                        <th>Status</th>
                                        <th>Actions</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {reservations.map((reservation) => (
                                        <tr key={reservation.id}>
                                            <td>{reservation.id}</td>
                                            <td>{reservation.user_name}</td>
                                            <td>{reservation.book_title}</td>
                                            <td>
                                                {formatDate(
                                                    reservation.reservation_date
                                                )}
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge ${
                                                        reservation.status ===
                                                        "active"
                                                            ? "badge-primary"
                                                            : reservation.status ===
                                                              "fulfilled"
                                                            ? "badge-success"
                                                            : "badge-secondary"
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
                            <p>No reservations found.</p>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}
