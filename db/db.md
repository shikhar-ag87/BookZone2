# Database Schema Documentation

This document provides a plain-English explanation of each table in the BookZone Library Management System database.

## User Management Tables

### `users`

The central users table that stores all user accounts (admins, librarians, and members). Each user has an `auth_user_id` field that links to their Supabase Authentication account, allowing us to connect authentication with application data. Users have roles (admin/librarian/member) and status (active/inactive) for access control.

### `member_profiles`

Extended profile information specific to library members. Stores contact details (phone, address), membership date, date of birth, and optional profile picture URL. One-to-one relationship with users table for members only.

## Catalog Tables

### `genres`

Lists all book genres/categories available in the library (e.g., Fiction, Science, Biography). Used for categorization, filtering, and personalized recommendations.

### `authors`

Stores information about book authors including name, biography, birth year, and country. Supports many-to-many relationships with books since books can have multiple authors and authors can write multiple books.

### `books`

The main catalog table containing book metadata like title, ISBN, description, publisher, publication year, language, and page count. Represents the abstract concept of a book (not physical copies).

### `book_genres`

Junction table creating many-to-many relationships between books and genres. A single book can belong to multiple genres (e.g., a book can be both "Science Fiction" and "Adventure").

### `book_authors`

Junction table creating many-to-many relationships between books and authors. Handles books with multiple authors or single authors with multiple books.

### `book_copies`

Represents physical copies of books in the library. Each book can have multiple copies, each with a unique copy number, condition (excellent/good/fair/poor/damaged), status (available/borrowed/reserved/maintenance/lost), and shelf location.

## Circulation Tables

### `loans`

Tracks all book checkouts (past and present). Records which member borrowed which copy, checkout date, due date, return date, renewal count, and current status (active/returned/overdue). Links to the librarian who processed the transaction.

### `reservations`

Manages book holds/reservations when a member wants a book that's currently unavailable. Tracks reservation date, status (active/fulfilled/cancelled/expired), expiry date, and whether the member was notified when the book became available.

### `fines`

Records all fines issued to members for overdue books or other violations. Stores the amount, reason, status (unpaid/paid/waived), relevant dates, and which admin/librarian waived it (if applicable). Links to the loan that caused the fine.

## Personalization Tables

### `user_genre_preferences`

Stores each member's preferred genres with preference scores (1-10). Used to generate personalized "recommended for you" book suggestions based on reading preferences. Many-to-many relationship between users and genres.

## System Tables

### `system_settings`

Key-value configuration store for library-wide settings like loan period (14 days), fine per day ($0.50), max books per member (5), max renewals (2), etc. Allows admins to configure the system without code changes.

## Key Relationships

-   **Users → Member Profiles**: One-to-one relationship (only for members)
-   **Users → Supabase Auth**: Linked via `auth_user_id` to connect app data with authentication
-   **Books → Book Copies**: One-to-many (one book can have many physical copies)
-   **Books ↔ Genres**: Many-to-many via `book_genres` junction table
-   **Books ↔ Authors**: Many-to-many via `book_authors` junction table
-   **Loans**: References user (borrower), book copy, and librarians who processed checkout/return
-   **Reservations**: References user (requester) and book (not specific copy)
-   **Fines**: References user, loan (optional), and admin/librarian who waived it
-   **User Genre Preferences**: Many-to-many between users and genres with preference scores

## Indexes

The schema includes indexes on:

-   Text search fields (book titles, author names) using both full-text search and trigram indexes
-   Foreign keys for join performance
-   Frequently filtered columns (status fields, dates)
-   The `auth_user_id` for fast authentication lookups

These indexes ensure fast search, filtering, and recommendation queries even as the database grows.
