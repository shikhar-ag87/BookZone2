/**
 * Member dashboard showing loans, fines, and recommendations.
 */
import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../services/api";
import { useAuth } from "../contexts/AuthContext";
import {
    Loan,
    Fine,
    Reservation,
    DashboardStats,
    RecommendedBook,
} from "../types";
import "./Dashboard.css";

export function MemberDashboard() {
    const { user } = useAuth();
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [loans, setLoans] = useState<Loan[]>([]);
    const [allLoans, setAllLoans] = useState<Loan[]>([]);
    const [fines, setFines] = useState<Fine[]>([]);
    const [reservations, setReservations] = useState<Reservation[]>([]);
    const [recommendations, setRecommendations] = useState<RecommendedBook[]>(
        []
    );
    const [loading, setLoading] = useState(true);
    const [expandedSections, setExpandedSections] = useState({
        allLoans: true,
        dueToday: true,
        dueSoon: true,
        overdue: true,
        reservations: true,
        fines: true,
        history: false,
    });

    useEffect(() => {
        fetchDashboardData();
    }, []);

    const fetchDashboardData = async () => {
        setLoading(true);
        try {
            // Fetch stats first
            const statsData = await api.get<DashboardStats>(
                "/analytics/dashboard-stats"
            );
            console.log("Dashboard stats:", statsData);
            setStats(statsData);

            // Fetch all other data
            const [
                activeLoansResponse,
                allLoansResponse,
                finesResponse,
                reservationsResponse,
            ] = await Promise.all([
                api
                    .get<any>("/loans?status=active&page=1&page_size=50")
                    .catch((err) => {
                        console.error("Loans error:", err);
                        return [];
                    }),
                api.get<any>("/loans?page=1&page_size=50").catch((err) => {
                    console.error("All loans error:", err);
                    return [];
                }),
                api.get<any>("/fines?page=1&page_size=50").catch((err) => {
                    console.error("Fines error:", err);
                    return [];
                }),
                api
                    .get<any>("/reservations?page=1&page_size=50")
                    .catch((err) => {
                        console.error("Reservations error:", err);
                        return [];
                    }),
            ]);

            console.log("Active loans response:", activeLoansResponse);
            console.log("All loans response:", allLoansResponse);
            console.log("Fines response:", finesResponse);
            console.log("Reservations response:", reservationsResponse);

            // Handle paginated responses or direct arrays
            const activeLoans = Array.isArray(activeLoansResponse)
                ? activeLoansResponse
                : activeLoansResponse?.loans ||
                  activeLoansResponse?.items ||
                  [];
            const allLoansData = Array.isArray(allLoansResponse)
                ? allLoansResponse
                : allLoansResponse?.loans || allLoansResponse?.items || [];
            const finesData = Array.isArray(finesResponse)
                ? finesResponse
                : finesResponse?.fines || finesResponse?.items || [];
            const reservationsData = Array.isArray(reservationsResponse)
                ? reservationsResponse
                : reservationsResponse?.reservations ||
                  reservationsResponse?.items ||
                  [];

            console.log("Processed active loans:", activeLoans);
            console.log("Processed all loans:", allLoansData);
            console.log("Processed fines:", finesData);
            console.log("Processed reservations:", reservationsData);

            setLoans(activeLoans);
            setAllLoans(allLoansData);
            setFines(finesData);
            setReservations(reservationsData);

            // Fetch recommendations separately (might fail if no preferences set)
            try {
                const recommendationsData = await api.get<RecommendedBook[]>(
                    "/analytics/recommended-for-me"
                );
                setRecommendations(recommendationsData || []);
            } catch (err) {
                console.log("No recommendations available yet");
                setRecommendations([]);
            }
        } catch (err) {
            console.error("Failed to fetch dashboard data:", err);
            // Set empty defaults on error
            setLoans([]);
            setAllLoans([]);
            setFines([]);
            setReservations([]);
            setRecommendations([]);
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString();
    };

    const getDaysUntilDue = (dueDate: string) => {
        const due = new Date(dueDate);
        const now = new Date();
        const diffTime = due.getTime() - now.getTime();
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        return diffDays;
    };

    const isOverdue = (dueDate: string) => {
        return getDaysUntilDue(dueDate) < 0;
    };

    const getDueTodayLoans = () => {
        return loans.filter((loan) => getDaysUntilDue(loan.due_date) === 0);
    };

    const getDueSoonLoans = () => {
        return loans.filter((loan) => {
            const days = getDaysUntilDue(loan.due_date);
            return days > 0 && days <= 3;
        });
    };

    const getOverdueLoans = () => {
        return loans.filter((loan) => isOverdue(loan.due_date));
    };

    const getActiveReservations = () => {
        return reservations.filter((r) => r.status === "active");
    };

    const getUnpaidFines = () => {
        return fines.filter((f) => f.status === "unpaid");
    };

    const getReturnedLoans = () => {
        return allLoans.filter((l) => l.status === "returned").slice(0, 10);
    };

    const toggleSection = (section: keyof typeof expandedSections) => {
        setExpandedSections((prev) => ({
            ...prev,
            [section]: !prev[section],
        }));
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

    const dueTodayLoans = getDueTodayLoans();
    const dueSoonLoans = getDueSoonLoans();
    const overdueLoans = getOverdueLoans();
    const activeReservations = getActiveReservations();
    const unpaidFines = getUnpaidFines();
    const returnedLoans = getReturnedLoans();

    return (
        <div className="container">
            <div className="dashboard-header">
                <h1>Welcome back, {user?.full_name}! 📚</h1>
                <p>Your personal library dashboard</p>
                {user && (
                    <p style={{ fontSize: "0.875rem", color: "#888" }}>
                        Logged in as: {user.email} (ID: {user.id}, Role:{" "}
                        {user.role})
                    </p>
                )}
            </div>

            {/* Stats Overview */}
            {stats && (
                <div className="stats-grid">
                    <div className="stat-card card">
                        <div className="stat-icon">📚</div>
                        <div className="stat-content">
                            <div className="stat-value">
                                {stats.active_loans || 0}
                            </div>
                            <div className="stat-label">Currently Borrowed</div>
                        </div>
                    </div>

                    <div
                        className={`stat-card card ${
                            overdueLoans.length > 0 ? "stat-danger" : ""
                        }`}
                    >
                        <div className="stat-icon">⏰</div>
                        <div className="stat-content">
                            <div className="stat-value">
                                {overdueLoans.length}
                            </div>
                            <div className="stat-label">Overdue Items</div>
                        </div>
                    </div>

                    <div
                        className={`stat-card card ${
                            unpaidFines.length > 0 ? "stat-warning" : ""
                        }`}
                    >
                        <div className="stat-icon">💳</div>
                        <div className="stat-content">
                            <div className="stat-value">
                                ${stats.unpaid_fines?.toFixed(2) || "0.00"}
                            </div>
                            <div className="stat-label">Unpaid Fines</div>
                        </div>
                    </div>

                    <div className="stat-card card">
                        <div className="stat-icon">🔖</div>
                        <div className="stat-content">
                            <div className="stat-value">
                                {activeReservations.length}
                            </div>
                            <div className="stat-label">
                                Active Reservations
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Urgent: Overdue Books */}
            {overdueLoans.length > 0 && (
                <div className="dashboard-section urgent-section">
                    <div
                        className="section-header"
                        onClick={() => toggleSection("overdue")}
                    >
                        <h2>🚨 Overdue Books ({overdueLoans.length})</h2>
                        <span className="toggle-icon">
                            {expandedSections.overdue ? "▼" : "▶"}
                        </span>
                    </div>
                    {expandedSections.overdue && (
                        <div className="data-table card alert-danger">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Book Title</th>
                                        <th>Copy #</th>
                                        <th>Was Due</th>
                                        <th>Days Overdue</th>
                                        <th>Checkout Date</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {overdueLoans.map((loan) => (
                                        <tr
                                            key={loan.id}
                                            className="row-danger"
                                        >
                                            <td>
                                                <Link
                                                    to={`/books/${loan.book_id}`}
                                                    className="book-link"
                                                >
                                                    <strong>
                                                        {loan.book_title}
                                                    </strong>
                                                </Link>
                                            </td>
                                            <td>#{loan.copy_number}</td>
                                            <td className="overdue-date">
                                                {formatDate(loan.due_date)}
                                            </td>
                                            <td>
                                                <span className="badge badge-danger">
                                                    {Math.abs(
                                                        getDaysUntilDue(
                                                            loan.due_date
                                                        )
                                                    )}{" "}
                                                    days
                                                </span>
                                            </td>
                                            <td>
                                                {formatDate(loan.checkout_date)}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                            <div className="section-note">
                                ⚠️ Please return these books as soon as possible
                                to avoid additional fines.
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Due Today */}
            {dueTodayLoans.length > 0 && (
                <div className="dashboard-section">
                    <div
                        className="section-header"
                        onClick={() => toggleSection("dueToday")}
                    >
                        <h2>📅 Due Today ({dueTodayLoans.length})</h2>
                        <span className="toggle-icon">
                            {expandedSections.dueToday ? "▼" : "▶"}
                        </span>
                    </div>
                    {expandedSections.dueToday && (
                        <div className="data-table card alert-warning">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Book Title</th>
                                        <th>Copy #</th>
                                        <th>Checked Out</th>
                                        <th>Renewals Used</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {dueTodayLoans.map((loan) => (
                                        <tr key={loan.id}>
                                            <td>
                                                <Link
                                                    to={`/books/${loan.book_id}`}
                                                    className="book-link"
                                                >
                                                    {loan.book_title}
                                                </Link>
                                            </td>
                                            <td>#{loan.copy_number}</td>
                                            <td>
                                                {formatDate(loan.checkout_date)}
                                            </td>
                                            <td>
                                                {loan.renewal_count || 0} of 2
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                            <div className="section-note">
                                📌 These books are due today. Contact a
                                librarian to return or renew them.
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* All Borrowed Books */}
            {loans.length > 0 && (
                <div className="dashboard-section">
                    <div
                        className="section-header"
                        onClick={() => toggleSection("allLoans")}
                    >
                        <h2>📚 My Borrowed Books ({loans.length})</h2>
                        <span className="toggle-icon">
                            {expandedSections.allLoans ? "▼" : "▶"}
                        </span>
                    </div>
                    {expandedSections.allLoans && (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Book Title</th>
                                        <th>Copy #</th>
                                        <th>Checked Out</th>
                                        <th>Due Date</th>
                                        <th>Status</th>
                                        <th>Renewals</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {loans.map((loan) => {
                                        const daysUntil = getDaysUntilDue(
                                            loan.due_date
                                        );
                                        const isOverdue = daysUntil < 0;
                                        const isDueToday = daysUntil === 0;
                                        const isDueSoon =
                                            daysUntil > 0 && daysUntil <= 3;

                                        return (
                                            <tr key={loan.id}>
                                                <td>
                                                    <Link
                                                        to={`/books/${loan.book_id}`}
                                                        className="book-link"
                                                    >
                                                        {loan.book_title}
                                                    </Link>
                                                </td>
                                                <td>#{loan.copy_number}</td>
                                                <td>
                                                    {formatDate(
                                                        loan.checkout_date
                                                    )}
                                                </td>
                                                <td>
                                                    {formatDate(loan.due_date)}
                                                </td>
                                                <td>
                                                    {isOverdue ? (
                                                        <span className="badge badge-danger">
                                                            Overdue (
                                                            {Math.abs(
                                                                daysUntil
                                                            )}{" "}
                                                            days)
                                                        </span>
                                                    ) : isDueToday ? (
                                                        <span className="badge badge-warning">
                                                            Due Today
                                                        </span>
                                                    ) : isDueSoon ? (
                                                        <span className="badge badge-warning">
                                                            Due in {daysUntil}{" "}
                                                            days
                                                        </span>
                                                    ) : (
                                                        <span className="badge badge-success">
                                                            On Time
                                                        </span>
                                                    )}
                                                </td>
                                                <td>
                                                    {loan.renewal_count || 0} of
                                                    2
                                                </td>
                                            </tr>
                                        );
                                    })}
                                </tbody>
                            </table>
                            <div className="section-note">
                                📖 Contact a librarian to renew or return books.
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Due Soon (3 days) */}
            {dueSoonLoans.length > 0 && (
                <div className="dashboard-section">
                    <div
                        className="section-header"
                        onClick={() => toggleSection("dueSoon")}
                    >
                        <h2>⏳ Due Soon ({dueSoonLoans.length})</h2>
                        <span className="toggle-icon">
                            {expandedSections.dueSoon ? "▼" : "▶"}
                        </span>
                    </div>
                    {expandedSections.dueSoon && (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Book Title</th>
                                        <th>Copy #</th>
                                        <th>Due Date</th>
                                        <th>Days Left</th>
                                        <th>Can Renew?</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {dueSoonLoans.map((loan) => (
                                        <tr key={loan.id}>
                                            <td>
                                                <Link
                                                    to={`/books/${loan.book_id}`}
                                                    className="book-link"
                                                >
                                                    {loan.book_title}
                                                </Link>
                                            </td>
                                            <td>#{loan.copy_number}</td>
                                            <td>{formatDate(loan.due_date)}</td>
                                            <td>
                                                <span className="badge badge-warning">
                                                    {getDaysUntilDue(
                                                        loan.due_date
                                                    )}{" "}
                                                    days
                                                </span>
                                            </td>
                                            <td>
                                                {(loan.renewal_count || 0) <
                                                2 ? (
                                                    <span className="badge badge-success">
                                                        ✓ Yes
                                                    </span>
                                                ) : (
                                                    <span className="badge badge-secondary">
                                                        ✗ No
                                                    </span>
                                                )}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            )}

            {/* Active Reservations */}
            {activeReservations.length > 0 && (
                <div className="dashboard-section">
                    <div
                        className="section-header"
                        onClick={() => toggleSection("reservations")}
                    >
                        <h2>
                            🔖 Active Reservations ({activeReservations.length})
                        </h2>
                        <span className="toggle-icon">
                            {expandedSections.reservations ? "▼" : "▶"}
                        </span>
                    </div>
                    {expandedSections.reservations && (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Book Title</th>
                                        <th>Reserved On</th>
                                        <th>Your Position</th>
                                        <th>Expires</th>
                                        <th>Status</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {activeReservations.map((reservation) => (
                                        <tr key={reservation.id}>
                                            <td>
                                                <Link
                                                    to={`/books/${reservation.book_id}`}
                                                    className="book-link"
                                                >
                                                    {reservation.book_title}
                                                </Link>
                                            </td>
                                            <td>
                                                {formatDate(
                                                    reservation.reservation_date
                                                )}
                                            </td>
                                            <td>
                                                {reservation.queue_position ? (
                                                    <span className="badge badge-info">
                                                        Position #
                                                        {
                                                            reservation.queue_position
                                                        }
                                                    </span>
                                                ) : (
                                                    "—"
                                                )}
                                            </td>
                                            <td>
                                                {reservation.expiry_date
                                                    ? formatDate(
                                                          reservation.expiry_date
                                                      )
                                                    : "—"}
                                            </td>
                                            <td>
                                                <span
                                                    className={`badge badge-${
                                                        reservation.notified
                                                            ? "success"
                                                            : "primary"
                                                    }`}
                                                >
                                                    {reservation.notified
                                                        ? "✓ Ready"
                                                        : "Waiting"}
                                                </span>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                            <div className="section-note">
                                📬 You'll be notified when your reserved books
                                become available.
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Unpaid Fines */}
            {unpaidFines.length > 0 && (
                <div className="dashboard-section">
                    <div
                        className="section-header"
                        onClick={() => toggleSection("fines")}
                    >
                        <h2>💰 Unpaid Fines ({unpaidFines.length})</h2>
                        <span className="toggle-icon">
                            {expandedSections.fines ? "▼" : "▶"}
                        </span>
                    </div>
                    {expandedSections.fines && (
                        <div className="data-table card alert-warning">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Book</th>
                                        <th>Amount</th>
                                        <th>Reason</th>
                                        <th>Issued Date</th>
                                        <th>Days Outstanding</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {unpaidFines.map((fine) => (
                                        <tr key={fine.id}>
                                            <td>{fine.book_title || "N/A"}</td>
                                            <td className="fine-amount">
                                                <strong>
                                                    ${fine.amount.toFixed(2)}
                                                </strong>
                                            </td>
                                            <td>{fine.reason}</td>
                                            <td>
                                                {formatDate(fine.issued_date)}
                                            </td>
                                            <td>
                                                {Math.abs(
                                                    getDaysUntilDue(
                                                        fine.issued_date
                                                    )
                                                )}{" "}
                                                days
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                            <div className="section-note">
                                💳 Total:{" "}
                                <strong>
                                    $
                                    {unpaidFines
                                        .reduce((sum, f) => sum + f.amount, 0)
                                        .toFixed(2)}
                                </strong>{" "}
                                — Contact a librarian to pay your fines.
                            </div>
                        </div>
                    )}
                </div>
            )}

            {/* Loan History */}
            {returnedLoans.length > 0 && (
                <div className="dashboard-section">
                    <div
                        className="section-header"
                        onClick={() => toggleSection("history")}
                    >
                        <h2>📜 Recent History ({returnedLoans.length})</h2>
                        <span className="toggle-icon">
                            {expandedSections.history ? "▼" : "▶"}
                        </span>
                    </div>
                    {expandedSections.history && (
                        <div className="data-table card">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Book Title</th>
                                        <th>Checked Out</th>
                                        <th>Returned</th>
                                        <th>Duration</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {returnedLoans.map((loan) => (
                                        <tr key={loan.id}>
                                            <td>
                                                <Link
                                                    to={`/books/${loan.book_id}`}
                                                    className="book-link"
                                                >
                                                    {loan.book_title}
                                                </Link>
                                            </td>
                                            <td>
                                                {formatDate(loan.checkout_date)}
                                            </td>
                                            <td>
                                                {loan.return_date
                                                    ? formatDate(
                                                          loan.return_date
                                                      )
                                                    : "—"}
                                            </td>
                                            <td>
                                                {loan.return_date
                                                    ? Math.ceil(
                                                          (new Date(
                                                              loan.return_date
                                                          ).getTime() -
                                                              new Date(
                                                                  loan.checkout_date
                                                              ).getTime()) /
                                                              (1000 *
                                                                  60 *
                                                                  60 *
                                                                  24)
                                                      ) + " days"
                                                    : "—"}
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            )}

            {/* Empty State for No Active Loans */}
            {loans.length === 0 && (
                <div className="dashboard-section">
                    <div className="empty-state card">
                        <div className="empty-icon">📚</div>
                        <h3>No Active Loans</h3>
                        <p>
                            You don't have any books checked out right now.
                            <br />
                            <Link to="/catalog">Browse the catalog</Link> to
                            find your next great read!
                        </p>
                    </div>
                </div>
            )}

            {/* Recommendations */}
            {recommendations.length > 0 && (
                <div className="dashboard-section">
                    <h2>✨ Recommended for You</h2>
                    <div className="recommendations-grid">
                        {recommendations.slice(0, 4).map((rec) => (
                            <Link
                                to={`/books/${rec.book_id}`}
                                key={rec.book_id}
                                className="recommendation-card card"
                            >
                                <div className="recommendation-cover">
                                    {rec.cover_image_url ? (
                                        <img
                                            src={rec.cover_image_url}
                                            alt={rec.title}
                                        />
                                    ) : (
                                        <div className="book-cover-placeholder">
                                            📚
                                        </div>
                                    )}
                                </div>
                                <div className="recommendation-info">
                                    <h4>{rec.title}</h4>
                                    <p>{rec.authors.join(", ")}</p>
                                    <span className="recommendation-reason">
                                        {rec.reason}
                                    </span>
                                </div>
                            </Link>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}
