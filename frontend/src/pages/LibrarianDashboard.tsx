/**
 * Librarian dashboard for managing checkouts, returns, and inventory.
 */
import { useState, useEffect } from "react";
import { api } from "../services/api";
import { useAuth } from "../contexts/AuthContext";
import { DashboardStats, Loan } from "../types";
import "./Dashboard.css";

export function LibrarianDashboard() {
    const { user } = useAuth();
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [recentLoans, setRecentLoans] = useState<Loan[]>([]);
    const [overdueLoans, setOverdueLoans] = useState<Loan[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchDashboardData();
    }, []);

    const fetchDashboardData = async () => {
        setLoading(true);
        try {
            const [statsData, loansData, overdueData] = await Promise.all([
                api.get<DashboardStats>("/analytics/dashboard-stats"),
                api.get<Loan[]>("/loans?page=1&page_size=10"),
                api.get<Loan[]>("/loans?status=overdue&page=1&page_size=10"),
            ]);

            setStats(statsData);
            setRecentLoans(loansData);
            setOverdueLoans(overdueData);
        } catch (err) {
            console.error("Failed to fetch dashboard data:", err);
        } finally {
            setLoading(false);
        }
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString();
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
                <h1>Librarian Dashboard</h1>
                <p>Manage library operations and inventory</p>
            </div>

            {/* Stats Overview */}
            {stats && (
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
                            <div className="stat-label">Available Copies</div>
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
            )}

            {/* Overdue Loans */}
            {overdueLoans.length > 0 && (
                <div className="dashboard-section">
                    <h2>Overdue Loans ({overdueLoans.length})</h2>
                    <div className="data-table card">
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
                                        <td>{loan.days_overdue}</td>
                                        <td className="fine-amount">
                                            ${loan.fine_amount.toFixed(2)}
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
        </div>
    );
}
