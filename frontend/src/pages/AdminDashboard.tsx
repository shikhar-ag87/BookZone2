/**
 * Admin dashboard for system management and user administration.
 */
import { useState, useEffect } from "react";
import { api } from "../services/api";
import { DashboardStats, UserDetail } from "../types";
import "./Dashboard.css";

export function AdminDashboard() {
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [users, setUsers] = useState<UserDetail[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchDashboardData();
    }, []);

    const fetchDashboardData = async () => {
        setLoading(true);
        try {
            const [statsData, usersData] = await Promise.all([
                api.get<DashboardStats>("/analytics/dashboard-stats"),
                api.get<UserDetail[]>("/users?page=1&page_size=10"),
            ]);

            setStats(statsData);
            setUsers(usersData);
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
                <h1>Admin Dashboard</h1>
                <p>System management and user administration</p>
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
                                {stats.total_copies || 0}
                            </div>
                            <div className="stat-label">Total Copies</div>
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
                        <div className="stat-icon">✅</div>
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
                        <div className="stat-icon">💰</div>
                        <div className="stat-content">
                            <div className="stat-value">
                                $
                                {stats.total_fines_collected?.toFixed(2) ||
                                    "0.00"}
                            </div>
                            <div className="stat-label">Fines Collected</div>
                        </div>
                    </div>
                </div>
            )}

            {/* Recent Users */}
            <div className="dashboard-section">
                <h2>Recent Users</h2>
                {users.length > 0 ? (
                    <div className="data-table card">
                        <table>
                            <thead>
                                <tr>
                                    <th>Name</th>
                                    <th>Email</th>
                                    <th>Role</th>
                                    <th>Status</th>
                                    <th>Created At</th>
                                </tr>
                            </thead>
                            <tbody>
                                {users.map((user) => (
                                    <tr key={user.id}>
                                        <td>{user.full_name}</td>
                                        <td>{user.email}</td>
                                        <td>
                                            <span
                                                className={`badge ${getRoleBadgeClass(
                                                    user.role
                                                )}`}
                                            >
                                                {user.role}
                                            </span>
                                        </td>
                                        <td>
                                            <span
                                                className={`badge ${getStatusBadgeClass(
                                                    user.status
                                                )}`}
                                            >
                                                {user.status}
                                            </span>
                                        </td>
                                        <td>{formatDate(user.created_at)}</td>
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
        </div>
    );
}
