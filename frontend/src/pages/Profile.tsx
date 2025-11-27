import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import api from "../services/api";
import "../styles/Profile.css";

interface MemberProfile {
    id: number;
    user_id: number;
    phone?: string;
    address?: string;
    date_of_birth?: string;
    membership_date: string;
    profile_picture_url?: string;
    created_at: string;
    updated_at: string;
}

interface UserProfile {
    id: number;
    email: string;
    full_name: string;
    role: string;
    status: string;
    created_at: string;
    updated_at: string;
    profile?: MemberProfile;
}

interface GenrePreference {
    genre_id: number;
    genre_name: string;
    preference_score: number;
}

interface Genre {
    id: number;
    name: string;
}

const Profile: React.FC = () => {
    const { user: authUser } = useAuth();
    const navigate = useNavigate();
    const [profile, setProfile] = useState<UserProfile | null>(null);
    const [genres, setGenres] = useState<Genre[]>([]);
    const [genrePreferences, setGenrePreferences] = useState<GenrePreference[]>(
        []
    );
    const [loading, setLoading] = useState(true);
    const [editing, setEditing] = useState(false);
    const [editingGenres, setEditingGenres] = useState(false);
    const [saving, setSaving] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState<string | null>(null);

    const [formData, setFormData] = useState({
        full_name: "",
        phone: "",
        address: "",
        date_of_birth: "",
        profile_picture_url: "",
    });

    const [tempGenrePrefs, setTempGenrePrefs] = useState<
        Record<number, number>
    >({});

    useEffect(() => {
        fetchProfile();
        if (authUser?.role === "member") {
            fetchGenres();
            fetchGenrePreferences();
        }
    }, []);

    const fetchProfile = async () => {
        try {
            setLoading(true);
            const data = await api.get<UserProfile>("/users/me");
            setProfile(data);
            setFormData({
                full_name: data.full_name || "",
                phone: data.profile?.phone || "",
                address: data.profile?.address || "",
                date_of_birth: data.profile?.date_of_birth || "",
                profile_picture_url: data.profile?.profile_picture_url || "",
            });
        } catch (err: any) {
            setError(err.response?.data?.detail || "Failed to load profile");
        } finally {
            setLoading(false);
        }
    };

    const fetchGenres = async () => {
        try {
            const data = await api.get<Genre[]>("/books/metadata/genres");
            setGenres(data);
        } catch (err) {
            console.error("Failed to fetch genres:", err);
        }
    };

    const fetchGenrePreferences = async () => {
        try {
            const data = await api.get<GenrePreference[]>(
                "/users/me/genre-preferences"
            );
            setGenrePreferences(data);
            const prefs: Record<number, number> = {};
            data.forEach((p) => (prefs[p.genre_id] = p.preference_score));
            setTempGenrePrefs(prefs);
        } catch (err) {
            console.error("Failed to fetch genre preferences:", err);
        }
    };

    const handleChange = (
        e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
    ) => {
        const { name, value } = e.target;
        setFormData((prev) => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);
        setSuccess(null);
        setSaving(true);

        try {
            const updateData: any = {
                full_name: formData.full_name,
            };

            if (authUser?.role === "member") {
                updateData.phone = formData.phone || null;
                updateData.address = formData.address || null;
                updateData.date_of_birth = formData.date_of_birth || null;
                updateData.profile_picture_url =
                    formData.profile_picture_url || null;
            }

            const updatedProfile = await api.put<UserProfile>(
                "/users/me",
                updateData
            );
            setProfile(updatedProfile);
            setSuccess("Profile updated successfully!");
            setEditing(false);
        } catch (err: any) {
            setError(err.response?.data?.detail || "Failed to update profile");
        } finally {
            setSaving(false);
        }
    };

    const handleCancel = () => {
        setFormData({
            full_name: profile?.full_name || "",
            phone: profile?.profile?.phone || "",
            address: profile?.profile?.address || "",
            date_of_birth: profile?.profile?.date_of_birth || "",
            profile_picture_url: profile?.profile?.profile_picture_url || "",
        });
        setEditing(false);
        setError(null);
        setSuccess(null);
    };

    const handleGenrePreferenceChange = (genreId: number, score: number) => {
        setTempGenrePrefs((prev) => ({
            ...prev,
            [genreId]: score,
        }));
    };

    const handleRemoveGenrePreference = (genreId: number) => {
        setTempGenrePrefs((prev) => {
            const newPrefs = { ...prev };
            delete newPrefs[genreId];
            return newPrefs;
        });
    };

    const handleSaveGenrePreferences = async () => {
        setSaving(true);
        setError(null);
        setSuccess(null);

        try {
            const preferences = Object.entries(tempGenrePrefs).map(
                ([genreId, score]) => ({
                    genre_id: parseInt(genreId),
                    preference_score: score,
                })
            );

            await api.put("/users/me/genre-preferences", preferences);
            await fetchGenrePreferences();
            setSuccess("Genre preferences updated successfully!");
            setEditingGenres(false);
        } catch (err: any) {
            setError(
                err.response?.data?.detail ||
                    "Failed to update genre preferences"
            );
        } finally {
            setSaving(false);
        }
    };

    const handleCancelGenrePreferences = () => {
        const prefs: Record<number, number> = {};
        genrePreferences.forEach(
            (p) => (prefs[p.genre_id] = p.preference_score)
        );
        setTempGenrePrefs(prefs);
        setEditingGenres(false);
        setError(null);
        setSuccess(null);
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString("en-US", {
            year: "numeric",
            month: "long",
            day: "numeric",
        });
    };

    if (loading) {
        return (
            <div className="profile-container">
                <div className="loading">Loading profile...</div>
            </div>
        );
    }

    if (!profile) {
        return (
            <div className="profile-container">
                <div className="error">Failed to load profile</div>
            </div>
        );
    }

    return (
        <div className="profile-container">
            <div className="profile-header">
                <h1>My Profile</h1>
                <button onClick={() => navigate(-1)} className="btn-back">
                    ← Back
                </button>
            </div>

            {error && <div className="alert alert-error">{error}</div>}
            {success && <div className="alert alert-success">{success}</div>}

            <div className="profile-content">
                <div className="profile-card">
                    <div className="profile-avatar">
                        {profile.profile?.profile_picture_url ? (
                            <img
                                src={profile.profile.profile_picture_url}
                                alt={profile.full_name}
                                className="avatar-image"
                                onError={(e) => {
                                    e.currentTarget.style.display = "none";
                                    e.currentTarget.nextElementSibling?.classList.remove(
                                        "hidden"
                                    );
                                }}
                            />
                        ) : null}
                        <div
                            className={`avatar-circle ${
                                profile.profile?.profile_picture_url
                                    ? "hidden"
                                    : ""
                            }`}
                        >
                            {profile.full_name.charAt(0).toUpperCase()}
                        </div>
                        <div className="profile-role-badge">{profile.role}</div>
                    </div>

                    {!editing && !editingGenres ? (
                        <div className="profile-view">
                            <div className="profile-section">
                                <h2>Personal Information</h2>
                                <div className="info-grid">
                                    <div className="info-item">
                                        <label>Full Name</label>
                                        <p>{profile.full_name}</p>
                                    </div>
                                    <div className="info-item">
                                        <label>Email</label>
                                        <p>{profile.email}</p>
                                    </div>
                                    {profile.role === "member" && (
                                        <>
                                            <div className="info-item">
                                                <label>Phone</label>
                                                <p>
                                                    {profile.profile?.phone ||
                                                        "Not provided"}
                                                </p>
                                            </div>
                                            <div className="info-item">
                                                <label>Address</label>
                                                <p>
                                                    {profile.profile?.address ||
                                                        "Not provided"}
                                                </p>
                                            </div>
                                            <div className="info-item">
                                                <label>Date of Birth</label>
                                                <p>
                                                    {profile.profile
                                                        ?.date_of_birth
                                                        ? formatDate(
                                                              profile.profile
                                                                  .date_of_birth
                                                          )
                                                        : "Not provided"}
                                                </p>
                                            </div>
                                            <div className="info-item">
                                                <label>Profile Picture</label>
                                                <p>
                                                    {profile.profile
                                                        ?.profile_picture_url ? (
                                                        <a
                                                            href={
                                                                profile.profile
                                                                    .profile_picture_url
                                                            }
                                                            target="_blank"
                                                            rel="noopener noreferrer"
                                                        >
                                                            View Image
                                                        </a>
                                                    ) : (
                                                        "Not provided"
                                                    )}
                                                </p>
                                            </div>
                                            <div className="info-item">
                                                <label>Membership Date</label>
                                                <p>
                                                    {profile.profile
                                                        ?.membership_date
                                                        ? formatDate(
                                                              profile.profile
                                                                  .membership_date
                                                          )
                                                        : "N/A"}
                                                </p>
                                            </div>
                                        </>
                                    )}
                                </div>
                            </div>

                            <div className="profile-section">
                                <h2>Account Information</h2>
                                <div className="info-grid">
                                    <div className="info-item">
                                        <label>Role</label>
                                        <p className="role-display">
                                            {profile.role}
                                        </p>
                                    </div>
                                    <div className="info-item">
                                        <label>Status</label>
                                        <p
                                            className={`status-badge status-${profile.status}`}
                                        >
                                            {profile.status}
                                        </p>
                                    </div>
                                    <div className="info-item">
                                        <label>Registration Date</label>
                                        <p>{formatDate(profile.created_at)}</p>
                                    </div>
                                    <div className="info-item">
                                        <label>Last Updated</label>
                                        <p>{formatDate(profile.updated_at)}</p>
                                    </div>
                                </div>
                            </div>

                            {profile.role === "member" && (
                                <div className="profile-section">
                                    <div className="section-header">
                                        <h2>Genre Preferences</h2>
                                        {!editingGenres && (
                                            <button
                                                onClick={() =>
                                                    setEditingGenres(true)
                                                }
                                                className="btn btn-secondary btn-sm"
                                            >
                                                Edit Preferences
                                            </button>
                                        )}
                                    </div>
                                    {genrePreferences.length > 0 ? (
                                        <div className="genre-preferences">
                                            {genrePreferences.map((pref) => (
                                                <div
                                                    key={pref.genre_id}
                                                    className="genre-pref-item"
                                                >
                                                    <span className="genre-name">
                                                        {pref.genre_name}
                                                    </span>
                                                    <span className="preference-score">
                                                        {"★".repeat(
                                                            Math.min(
                                                                pref.preference_score,
                                                                10
                                                            )
                                                        )}
                                                        <span className="score-text">
                                                            (
                                                            {
                                                                pref.preference_score
                                                            }
                                                            /10)
                                                        </span>
                                                    </span>
                                                </div>
                                            ))}
                                        </div>
                                    ) : (
                                        <p className="no-data">
                                            No genre preferences set. Click
                                            "Edit Preferences" to add some!
                                        </p>
                                    )}
                                </div>
                            )}

                            <div className="profile-actions">
                                <button
                                    onClick={() => setEditing(true)}
                                    className="btn btn-primary"
                                >
                                    Edit Profile
                                </button>
                            </div>
                        </div>
                    ) : editing ? (
                        <form onSubmit={handleSubmit} className="profile-edit">
                            <div className="profile-section">
                                <h2>Edit Personal Information</h2>
                                <div className="form-grid">
                                    <div className="form-group">
                                        <label htmlFor="full_name">
                                            Full Name *
                                        </label>
                                        <input
                                            type="text"
                                            id="full_name"
                                            name="full_name"
                                            value={formData.full_name}
                                            onChange={handleChange}
                                            required
                                            disabled={saving}
                                        />
                                    </div>

                                    <div className="form-group">
                                        <label htmlFor="email">
                                            Email (read-only)
                                        </label>
                                        <input
                                            type="email"
                                            id="email"
                                            value={profile.email}
                                            disabled
                                            className="readonly-field"
                                        />
                                    </div>

                                    {profile.role === "member" && (
                                        <>
                                            <div className="form-group">
                                                <label htmlFor="phone">
                                                    Phone
                                                </label>
                                                <input
                                                    type="tel"
                                                    id="phone"
                                                    name="phone"
                                                    value={formData.phone}
                                                    onChange={handleChange}
                                                    placeholder="e.g., +1 234 567 8900"
                                                    disabled={saving}
                                                />
                                            </div>

                                            <div className="form-group full-width">
                                                <label htmlFor="address">
                                                    Address
                                                </label>
                                                <textarea
                                                    id="address"
                                                    name="address"
                                                    value={formData.address}
                                                    onChange={handleChange}
                                                    placeholder="Enter your address"
                                                    rows={3}
                                                    disabled={saving}
                                                />
                                            </div>

                                            <div className="form-group">
                                                <label htmlFor="date_of_birth">
                                                    Date of Birth
                                                </label>
                                                <input
                                                    type="date"
                                                    id="date_of_birth"
                                                    name="date_of_birth"
                                                    value={
                                                        formData.date_of_birth
                                                    }
                                                    onChange={handleChange}
                                                    disabled={saving}
                                                />
                                            </div>

                                            <div className="form-group">
                                                <label htmlFor="profile_picture_url">
                                                    Profile Picture URL
                                                </label>
                                                <input
                                                    type="url"
                                                    id="profile_picture_url"
                                                    name="profile_picture_url"
                                                    value={
                                                        formData.profile_picture_url
                                                    }
                                                    onChange={handleChange}
                                                    placeholder="https://example.com/photo.jpg"
                                                    disabled={saving}
                                                />
                                            </div>
                                        </>
                                    )}
                                </div>
                            </div>

                            <div className="profile-actions">
                                <button
                                    type="submit"
                                    className="btn btn-primary"
                                    disabled={saving}
                                >
                                    {saving ? "Saving..." : "Save Changes"}
                                </button>
                                <button
                                    type="button"
                                    onClick={handleCancel}
                                    className="btn btn-secondary"
                                    disabled={saving}
                                >
                                    Cancel
                                </button>
                            </div>
                        </form>
                    ) : (
                        <div className="genre-preferences-edit">
                            <div className="profile-section">
                                <h2>Edit Genre Preferences</h2>
                                <p className="help-text">
                                    Select your favorite genres and rate them
                                    from 1-10
                                </p>
                                <div className="genre-list">
                                    {genres.map((genre) => {
                                        const score =
                                            tempGenrePrefs[genre.id] || 0;
                                        const isSelected = score > 0;

                                        return (
                                            <div
                                                key={genre.id}
                                                className="genre-item"
                                            >
                                                <div className="genre-header">
                                                    <label className="genre-checkbox">
                                                        <input
                                                            type="checkbox"
                                                            checked={isSelected}
                                                            onChange={(e) => {
                                                                if (
                                                                    e.target
                                                                        .checked
                                                                ) {
                                                                    handleGenrePreferenceChange(
                                                                        genre.id,
                                                                        5
                                                                    );
                                                                } else {
                                                                    handleRemoveGenrePreference(
                                                                        genre.id
                                                                    );
                                                                }
                                                            }}
                                                            disabled={saving}
                                                        />
                                                        <span className="genre-label">
                                                            {genre.name}
                                                        </span>
                                                    </label>
                                                </div>
                                                {isSelected && (
                                                    <div className="genre-score-slider">
                                                        <input
                                                            type="range"
                                                            min="1"
                                                            max="10"
                                                            value={score}
                                                            onChange={(e) =>
                                                                handleGenrePreferenceChange(
                                                                    genre.id,
                                                                    parseInt(
                                                                        e.target
                                                                            .value
                                                                    )
                                                                )
                                                            }
                                                            disabled={saving}
                                                        />
                                                        <span className="score-value">
                                                            {score}/10
                                                        </span>
                                                    </div>
                                                )}
                                            </div>
                                        );
                                    })}
                                </div>
                            </div>

                            <div className="profile-actions">
                                <button
                                    onClick={handleSaveGenrePreferences}
                                    className="btn btn-primary"
                                    disabled={saving}
                                >
                                    {saving ? "Saving..." : "Save Preferences"}
                                </button>
                                <button
                                    onClick={handleCancelGenrePreferences}
                                    className="btn btn-secondary"
                                    disabled={saving}
                                >
                                    Cancel
                                </button>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Profile;
