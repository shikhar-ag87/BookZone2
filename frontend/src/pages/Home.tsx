/**
 * Home/Landing page.
 */
import { Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import "./Home.css";

export function Home() {
    const { user } = useAuth();

    return (
        <div className="home-container">
            <section className="hero">
                <div className="container">
                    <div className="hero-content">
                        <h1 className="hero-title">
                            Welcome to{" "}
                            <span className="hero-brand">BookZone</span>
                        </h1>
                        <p className="hero-subtitle">
                            Your digital library management system. Discover,
                            borrow, and manage books with ease.
                        </p>
                        <div className="hero-actions">
                            {user ? (
                                <>
                                    <Link
                                        to="/catalog"
                                        className="btn btn-primary btn-lg"
                                    >
                                        Browse Catalog
                                    </Link>
                                    <Link
                                        to="/dashboard"
                                        className="btn btn-secondary btn-lg"
                                    >
                                        My Dashboard
                                    </Link>
                                </>
                            ) : (
                                <>
                                    <Link
                                        to="/register"
                                        className="btn btn-primary btn-lg"
                                    >
                                        Get Started
                                    </Link>
                                    <Link
                                        to="/catalog"
                                        className="btn btn-secondary btn-lg"
                                    >
                                        Browse Catalog
                                    </Link>
                                </>
                            )}
                        </div>
                    </div>
                </div>
            </section>

            <section className="features">
                <div className="container">
                    <h2 className="section-title">Features</h2>
                    <div className="grid grid-cols-3">
                        <div className="feature-card card">
                            <div className="feature-icon">📖</div>
                            <h3>Extensive Catalog</h3>
                            <p>
                                Browse thousands of books across multiple genres
                                and categories.
                            </p>
                        </div>

                        <div className="feature-card card">
                            <div className="feature-icon">🔍</div>
                            <h3>Smart Search</h3>
                            <p>
                                Find books quickly with our intelligent fuzzy
                                search algorithm.
                            </p>
                        </div>

                        <div className="feature-card card">
                            <div className="feature-icon">⭐</div>
                            <h3>Personalized Recommendations</h3>
                            <p>
                                Get book recommendations based on your genre
                                preferences and reading history.
                            </p>
                        </div>

                        <div className="feature-card card">
                            <div className="feature-icon">🔖</div>
                            <h3>Reservations</h3>
                            <p>
                                Reserve books and get notified when they become
                                available.
                            </p>
                        </div>

                        <div className="feature-card card">
                            <div className="feature-icon">💳</div>
                            <h3>Fine Management</h3>
                            <p>
                                View and pay your fines with transparent pricing
                                and tracking.
                            </p>
                        </div>
                    </div>
                </div>
            </section>
        </div>
    );
}
