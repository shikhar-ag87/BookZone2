import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { Navbar } from "./components/Navbar";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { Home } from "./pages/Home";
import { Login } from "./pages/Login";
import { Register } from "./pages/Register";
import { Catalog } from "./pages/Catalog";
import { BookDetail } from "./pages/BookDetail";
import { Search } from "./pages/Search";
import { MemberDashboard } from "./pages/MemberDashboard";
import { LibrarianDashboard } from "./pages/LibrarianDashboard";
import { AdminDashboard } from "./pages/AdminDashboard";
import Profile from "./pages/Profile";
import Recommendations from "./pages/Recommendations";

function App() {
    return (
        <BrowserRouter>
            <AuthProvider>
                <Navbar />
                <Routes>
                    <Route path="/" element={<Home />} />
                    <Route path="/login" element={<Login />} />
                    <Route path="/register" element={<Register />} />
                    <Route path="/catalog" element={<Catalog />} />
                    <Route path="/books/:id" element={<BookDetail />} />
                    <Route path="/search" element={<Search />} />
                    <Route
                        path="/recommendations"
                        element={
                            <ProtectedRoute>
                                <Recommendations />
                            </ProtectedRoute>
                        }
                    />

                    <Route
                        path="/profile"
                        element={
                            <ProtectedRoute>
                                <Profile />
                            </ProtectedRoute>
                        }
                    />

                    <Route
                        path="/dashboard"
                        element={
                            <ProtectedRoute>
                                <MemberDashboard />
                            </ProtectedRoute>
                        }
                    />

                    <Route
                        path="/manage"
                        element={
                            <ProtectedRoute
                                allowedRoles={["librarian", "admin"]}
                            >
                                <LibrarianDashboard />
                            </ProtectedRoute>
                        }
                    />

                    <Route
                        path="/admin"
                        element={
                            <ProtectedRoute allowedRoles={["admin"]}>
                                <AdminDashboard />
                            </ProtectedRoute>
                        }
                    />
                </Routes>
            </AuthProvider>
        </BrowserRouter>
    );
}

export default App;
