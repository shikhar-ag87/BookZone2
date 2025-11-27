/**
 * Navigation bar component with role-based links.
 */
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { useState, useEffect } from "react";
import api from "../services/api";
import "./Navbar.css";

interface MemberProfile {
    profile_picture_url?: string;
}

interface UserProfile {
    id: number;
    email: string;
    full_name: string;
    role: string;
    profile?: MemberProfile;
}

export function Navbar() {
    const { user, signOut } = useAuth();
    const navigate = useNavigate();
    const [profilePicture, setProfilePicture] = useState<string | null>(null);

    useEffect(() => {
        if (user && user.role === "member") {
            fetchProfilePicture();
        }
    }, [user]);

    const fetchProfilePicture = async () => {
        try {
            const data = await api.get<UserProfile>("/users/me");
            if (data.profile?.profile_picture_url) {
                setProfilePicture(data.profile.profile_picture_url);
            }
        } catch (error) {
            console.error("Failed to fetch profile picture:", error);
        }
    };

    const handleSignOut = async () => {
        await signOut();
        navigate("/login");
    };

    const getUserInitial = () => {
        return user?.full_name?.charAt(0).toUpperCase() || "U";
    };

    return (
        <nav className="navbar glass">
            <div className="container navbar-container">
                <Link to="/" className="navbar-brand">
                    <span className="brand-icon">📚</span>
                    <span className="brand-text">BookZone</span>
                </Link>

                <div className="navbar-links">
                    <Link to="/catalog" className="nav-link">
                        Catalog
                    </Link>
                    <Link to="/search" className="nav-link">
                        Search
                    </Link>

                    {user ? (
                        <>
                            <Link to="/dashboard" className="nav-link">
                                Dashboard
                            </Link>

                            <Link to="/profile" className="nav-link">
                                Profile
                            </Link>

                            {(user.role === "librarian" ||
                                user.role === "admin") && (
                                <Link to="/manage" className="nav-link">
                                    {user.role === "admin"
                                        ? "Admin Panel"
                                        : "Manage"}
                                </Link>
                            )}

                            {user.role === "member" && (
                                <Link
                                    to="/recommendations"
                                    className="nav-link"
                                >
                                    Recommendations
                                </Link>
                            )}

                            <div className="nav-user">
                                <Link
                                    to="/profile"
                                    className="user-profile-link"
                                >
                                    {profilePicture ? (
                                        <img
                                            src={profilePicture}
                                            alt={user.full_name}
                                            className="user-avatar"
                                            onError={(e) => {
                                                e.currentTarget.style.display =
                                                    "none";
                                                const fallback = e.currentTarget
                                                    .nextElementSibling as HTMLElement;
                                                if (fallback)
                                                    fallback.style.display =
                                                        "flex";
                                            }}
                                        />
                                    ) : null}
                                    <div
                                        className="user-avatar-fallback"
                                        style={{
                                            display: profilePicture
                                                ? "none"
                                                : "flex",
                                        }}
                                    >
                                        {getUserInitial()}
                                    </div>
                                    <div className="user-info">
                                        <span className="user-name">
                                            {user.full_name}
                                        </span>
                                        <span className="user-email">
                                            {user.email}
                                        </span>
                                    </div>
                                </Link>
                                <span
                                    className={`badge badge-${
                                        user.role === "admin"
                                            ? "danger"
                                            : user.role === "librarian"
                                            ? "warning"
                                            : "primary"
                                    }`}
                                >
                                    {user.role}
                                </span>
                                <button
                                    onClick={handleSignOut}
                                    className="btn btn-sm btn-secondary"
                                >
                                    Sign Out
                                </button>
                            </div>
                        </>
                    ) : (
                        <>
                            <Link
                                to="/login"
                                className="btn btn-sm btn-secondary"
                            >
                                Login
                            </Link>
                            <Link
                                to="/register"
                                className="btn btn-sm btn-primary"
                            >
                                Register
                            </Link>
                        </>
                    )}
                </div>
            </div>
        </nav>
    );
}
