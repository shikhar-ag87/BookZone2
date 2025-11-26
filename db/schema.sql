-- ============================================================
-- BookZone Library Management System - Database Schema
-- ============================================================
-- This schema uses Supabase (PostgreSQL) as the database.
-- All tables are designed to be simple and explainable.
--
-- Default System Settings:
--   - Loan period: 14 days
--   - Fine per day: $0.50
--   - Max books per member: 5
--   - Max renewal count: 2
-- ============================================================

-- ============================================================
-- EXTENSIONS (Enable FIRST before creating indexes)
-- ============================================================

-- Enable trigram extension for fuzzy text search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Drop tables if they exist (for clean re-runs)
DROP TABLE IF EXISTS user_genre_preferences CASCADE;
DROP TABLE IF EXISTS fines CASCADE;
DROP TABLE IF EXISTS reservations CASCADE;
DROP TABLE IF EXISTS loans CASCADE;
DROP TABLE IF EXISTS book_copies CASCADE;
DROP TABLE IF EXISTS book_authors CASCADE;
DROP TABLE IF EXISTS book_genres CASCADE;
DROP TABLE IF EXISTS books CASCADE;
DROP TABLE IF EXISTS authors CASCADE;
DROP TABLE IF EXISTS genres CASCADE;
DROP TABLE IF EXISTS member_profiles CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS system_settings CASCADE;

-- ============================================================
-- USERS & PROFILES
-- ============================================================

-- Main users table linking to Supabase Auth
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    auth_user_id VARCHAR(255) UNIQUE, -- Supabase Auth UID (nullable for backward compatibility)
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255), -- Optional if fully using Supabase auth
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'librarian', 'member')),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Member-specific profile information
CREATE TABLE member_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    phone VARCHAR(20),
    address TEXT,
    date_of_birth DATE,
    membership_date DATE DEFAULT CURRENT_DATE,
    profile_picture_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- CATALOG MANAGEMENT
-- ============================================================

-- Genres table
CREATE TABLE genres (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Authors table
CREATE TABLE authors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    biography TEXT,
    birth_year INTEGER,
    country VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Books table (catalog entries)
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    isbn VARCHAR(20) UNIQUE,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    publisher VARCHAR(255),
    publication_year INTEGER,
    language VARCHAR(50) DEFAULT 'English',
    page_count INTEGER,
    cover_image_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Book-Genre many-to-many relationship
CREATE TABLE book_genres (
    book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    genre_id INTEGER NOT NULL REFERENCES genres(id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, genre_id)
);

-- Book-Author many-to-many relationship
CREATE TABLE book_authors (
    book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES authors(id) ON DELETE CASCADE,
    PRIMARY KEY (book_id, author_id)
);

-- Physical copies of books
CREATE TABLE book_copies (
    id SERIAL PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    copy_number VARCHAR(50) UNIQUE NOT NULL, -- e.g., "B001-C001"
    condition VARCHAR(20) NOT NULL DEFAULT 'good' CHECK (condition IN ('excellent', 'good', 'fair', 'poor', 'damaged')),
    status VARCHAR(20) NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'borrowed', 'reserved', 'maintenance', 'lost')),
    location VARCHAR(100), -- Shelf location
    acquisition_date DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- CIRCULATION MANAGEMENT
-- ============================================================

-- Loans (checkouts)
CREATE TABLE loans (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    copy_id INTEGER NOT NULL REFERENCES book_copies(id) ON DELETE CASCADE,
    checkout_date DATE NOT NULL DEFAULT CURRENT_DATE,
    due_date DATE NOT NULL,
    return_date DATE,
    renewal_count INTEGER DEFAULT 0,
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'returned', 'overdue')),
    checked_out_by INTEGER REFERENCES users(id), -- Librarian who processed checkout
    returned_to INTEGER REFERENCES users(id), -- Librarian who processed return
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Reservations (holds)
CREATE TABLE reservations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    reservation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'fulfilled', 'cancelled', 'expired')),
    expiry_date TIMESTAMP, -- When the hold expires if not fulfilled
    notified BOOLEAN DEFAULT FALSE,
    fulfilled_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Fines
CREATE TABLE fines (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    loan_id INTEGER REFERENCES loans(id) ON DELETE SET NULL,
    amount DECIMAL(10, 2) NOT NULL,
    reason TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'unpaid' CHECK (status IN ('unpaid', 'paid', 'waived')),
    issued_date DATE DEFAULT CURRENT_DATE,
    paid_date DATE,
    waived_by INTEGER REFERENCES users(id), -- Admin/librarian who waived the fine
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- PERSONALIZATION
-- ============================================================

-- User genre preferences for recommendations
CREATE TABLE user_genre_preferences (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    genre_id INTEGER NOT NULL REFERENCES genres(id) ON DELETE CASCADE,
    preference_score INTEGER DEFAULT 5 CHECK (preference_score BETWEEN 1 AND 10),
    PRIMARY KEY (user_id, genre_id)
);

-- ============================================================
-- SYSTEM CONFIGURATION
-- ============================================================

-- System settings (key-value store for app configuration)
CREATE TABLE system_settings (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default system settings
INSERT INTO system_settings (key, value, description) VALUES
    ('loan_period_days', '14', 'Default loan period in days'),
    ('fine_per_day', '0.50', 'Fine amount per day for overdue books'),
    ('max_books_per_member', '5', 'Maximum number of books a member can borrow simultaneously'),
    ('max_renewals', '2', 'Maximum number of times a loan can be renewed'),
    ('reservation_expiry_days', '3', 'Days before an unfulfilled reservation expires'),
    ('library_name', 'BookZone Library', 'Name of the library'),
    ('library_email', 'contact@bookzone.edu', 'Contact email for the library');

-- ============================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================

-- Indexes on frequently searched text fields
CREATE INDEX idx_books_title ON books USING gin(to_tsvector('english', title));
CREATE INDEX idx_books_title_trgm ON books USING gin(title gin_trgm_ops); -- Requires pg_trgm extension
CREATE INDEX idx_authors_name ON authors USING gin(to_tsvector('english', name));
CREATE INDEX idx_authors_name_trgm ON authors USING gin(name gin_trgm_ops);

-- Indexes on foreign keys and frequently filtered columns
CREATE INDEX idx_users_auth_user_id ON users(auth_user_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_book_copies_book_id ON book_copies(book_id);
CREATE INDEX idx_book_copies_status ON book_copies(status);
CREATE INDEX idx_loans_user_id ON loans(user_id);
CREATE INDEX idx_loans_copy_id ON loans(copy_id);
CREATE INDEX idx_loans_status ON loans(status);
CREATE INDEX idx_loans_due_date ON loans(due_date);
CREATE INDEX idx_reservations_user_id ON reservations(user_id);
CREATE INDEX idx_reservations_book_id ON reservations(book_id);
CREATE INDEX idx_reservations_status ON reservations(status);
CREATE INDEX idx_fines_user_id ON fines(user_id);
CREATE INDEX idx_fines_status ON fines(status);

-- ============================================================
-- NOTES
-- ============================================================
-- 1. auth_user_id stores the Supabase Auth UUID to link authentication with app data
-- 2. All timestamps use TIMESTAMP (not TIMESTAMPTZ) for simplicity in this academic project
-- 3. Indexes on text fields support both full-text search and trigram fuzzy matching
-- 4. Foreign key constraints ensure referential integrity
-- 5. CHECK constraints enforce valid enum-like values
-- 6. ON DELETE CASCADE used where child records should be removed with parent
-- 7. ON DELETE SET NULL used where we want to keep historical records (e.g., fines after loan deletion)
