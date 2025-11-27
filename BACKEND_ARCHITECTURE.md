# BookZone Backend Architecture & SQL Queries Documentation

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Key Terminologies](#key-terminologies)
3. [Database Schema](#database-schema)
4. [SQL Query Patterns](#sql-query-patterns)
5. [How Backend Interacts with Database](#how-backend-interacts-with-database)
6. [Example Queries by Feature](#example-queries-by-feature)

---

## Architecture Overview

### Tech Stack

-   **Backend Framework**: FastAPI (Python)
-   **Database**: PostgreSQL via Supabase
-   **Authentication**: Supabase Auth (JWT tokens)
-   **ORM**: None (Direct SQL via Supabase Python client)
-   **API Style**: RESTful

### Architecture Pattern: 3-Layer Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       FRONTEND (React)                      │
│              HTTP Requests → JSON Responses                 │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                       │
│  ┌──────────────┐   ┌──────────────┐   ┌─────────────────┐ │
│  │   Routers    │ → │   Services   │ → │ Supabase Client │ │
│  │ (Endpoints)  │   │  (Business   │   │  (DB Wrapper)   │ │
│  │              │   │   Logic)     │   │                 │ │
│  └──────────────┘   └──────────────┘   └─────────────────┘ │
└────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              DATABASE (PostgreSQL/Supabase)                 │
│  Tables: users, books, loans, fines, reservations, etc.     │
└─────────────────────────────────────────────────────────────┘
```

---

## Key Terminologies

### 1. **Pydantic Models (Schemas)**

**What**: Python classes that define the structure of data for API requests/responses
**Why**: Type validation, automatic documentation, data serialization

**Example**:

```python
class BookCreateRequest(BaseModel):
    isbn: Optional[str] = Field(None, max_length=20)
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    publication_year: Optional[int] = Field(None, ge=1000, le=2100)
```

**Purpose**:

-   Validates incoming data (e.g., title must be 1-500 chars)
-   Auto-generates API documentation
-   Converts between Python objects and JSON
-   Type checking at runtime

**Location in Project**: `backend/schemas/` folder

---

### 2. **Database Models vs Pydantic Models**

**Database Models (Tables)**:

-   Actual structure in PostgreSQL
-   Defined in `db/schema.sql`
-   Real data storage with constraints

**Pydantic Models (Schemas)**:

-   Python classes for data validation
-   Used in API endpoints
-   Define request/response structure

**Example**:

```sql
-- DATABASE MODEL (in PostgreSQL)
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    isbn VARCHAR(20) UNIQUE
);
```

```python
# PYDANTIC MODEL (in Python)
class BookResponse(BaseModel):
    id: int
    title: str
    isbn: Optional[str]
```

---

### 3. **ORM vs Direct SQL**

**ORM (Object-Relational Mapping)**:

-   Tools like SQLAlchemy that let you write Python instead of SQL
-   Example: `db.query(Book).filter(Book.title == "Harry Potter")`

**Our Approach (Direct SQL via Supabase Client)**:

-   We use Supabase Python client which generates SQL queries
-   More control over queries
-   Example: `supabase_client.select("books", filters={"title": "Harry Potter"})`

**Why We Don't Use Full ORM**:

-   Supabase provides its own client library
-   Simpler for this project
-   Still abstracts away raw SQL

---

### 4. **Search Indices**

**What**: Database structures that speed up searches
**Why**: Without indices, searching requires scanning every row (slow)

**In Our Project**:

```sql
-- Trigram index for fuzzy text search on book titles
CREATE INDEX idx_books_title_trgm ON books USING gin (title gin_trgm_ops);

-- Regular index for foreign key lookups
CREATE INDEX idx_loans_user_id ON loans(user_id);
CREATE INDEX idx_loans_copy_id ON loans(copy_id);
```

**Analogy**: Like an index in a textbook - instead of reading every page to find "Python", you check the index which tells you "page 45, 67, 89"

**Types in Our DB**:

1. **GIN (Generalized Inverted Index)**: For full-text search using pg_trgm extension
2. **B-Tree (default)**: For exact matches, ranges, sorting

---

### 5. **Routers**

**What**: FastAPI modules that define API endpoints
**Location**: `backend/routers/` folder

**Structure**:

```python
router = APIRouter()

@router.get("/books")  # Endpoint: GET /books
async def list_books():
    # Handle request
    pass

@router.post("/books")  # Endpoint: POST /books
async def create_book():
    # Handle request
    pass
```

**In Our Project**:

-   `auth.py`: Login, register, token verification
-   `users.py`: User management, profiles, genre preferences
-   `books.py`: Book catalog, search, CRUD
-   `loans.py`: Checkout, return, renew
-   `fines.py`: Fine management
-   `reservations.py`: Book reservations
-   `analytics.py`: Dashboard stats, recommendations

---

### 6. **Services**

**What**: Modules containing business logic
**Location**: `backend/services/` folder

**Purpose**: Separate complex logic from API endpoints

**Example**:

```python
# services/fine_service.py
class FineService:
    async def calculate_overdue_fine(self, loan: dict):
        """Calculate fine based on days overdue and rate."""
        # Complex calculation logic
        pass

    async def generate_overdue_fines(self):
        """Auto-generate fines for all overdue loans."""
        # Batch processing logic
        pass
```

---

### 7. **Dependencies (Middleware)**

**What**: Reusable functions that run before endpoint handlers
**Location**: `backend/dependencies.py`

**Common Uses**:

-   Authentication (verify user token)
-   Authorization (check user role)
-   Database connections

**Example**:

```python
async def require_admin(current_user: dict = Depends(get_current_active_user)):
    """Only allow admin users."""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# Usage in endpoint
@router.delete("/users/{user_id}")
async def delete_user(user_id: int, admin: dict = Depends(require_admin)):
    # Only admins can reach this code
    pass
```

---

## Database Schema

### Core Tables

#### 1. **users** (13 rows - our accounts)

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,                -- Auto-incrementing ID
    auth_user_id VARCHAR(255) UNIQUE,     -- Supabase Auth UUID
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL,            -- 'admin', 'librarian', 'member'
    status VARCHAR(20) DEFAULT 'active',  -- 'active', 'inactive'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Indexes**:

-   `PRIMARY KEY (id)`: Fast lookups by user ID
-   `UNIQUE (email)`: Prevent duplicate emails
-   `INDEX idx_users_role`: Fast filtering by role

---

#### 2. **member_profiles** (Additional info for members)

```sql
CREATE TABLE member_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES users(id),
    phone VARCHAR(20),
    address TEXT,
    date_of_birth DATE,
    membership_date DATE DEFAULT CURRENT_DATE,
    profile_picture_url TEXT
);
```

**Relationship**: One-to-one with users (each member has one profile)

---

#### 3. **books** (Catalog entries)

```sql
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    isbn VARCHAR(20) UNIQUE,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    publisher VARCHAR(255),
    publication_year INTEGER,
    language VARCHAR(50) DEFAULT 'English',
    page_count INTEGER,
    cover_image_url TEXT
);
```

**Indexes**:

-   `idx_books_title_trgm`: Fuzzy search on titles
-   `idx_books_isbn`: Fast ISBN lookups

---

#### 4. **book_copies** (Physical copies)

```sql
CREATE TABLE book_copies (
    id SERIAL PRIMARY KEY,
    book_id INTEGER REFERENCES books(id),
    copy_number VARCHAR(50) UNIQUE,  -- e.g., "B001-C001"
    condition VARCHAR(20),           -- 'excellent', 'good', 'fair', 'poor'
    status VARCHAR(20),              -- 'available', 'borrowed', 'reserved'
    location VARCHAR(100)            -- Shelf location
);
```

**Key Concept**: One book can have multiple physical copies

---

#### 5. **loans** (Checkouts)

```sql
CREATE TABLE loans (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    copy_id INTEGER REFERENCES book_copies(id),
    checkout_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE,
    renewal_count INTEGER DEFAULT 0,
    status VARCHAR(20),  -- 'active', 'returned', 'overdue'
    checked_out_by INTEGER REFERENCES users(id)  -- Librarian who checked out
);
```

**Indexes**:

-   `idx_loans_user_id`: Fast lookup of user's loans
-   `idx_loans_status`: Filter by active/returned
-   `idx_loans_due_date`: Find overdue loans

---

#### 6. **Many-to-Many Junction Tables**

**book_genres** (Books can have multiple genres):

```sql
CREATE TABLE book_genres (
    book_id INTEGER REFERENCES books(id),
    genre_id INTEGER REFERENCES genres(id),
    PRIMARY KEY (book_id, genre_id)
);
```

**book_authors** (Books can have multiple authors):

```sql
CREATE TABLE book_authors (
    book_id INTEGER REFERENCES books(id),
    author_id INTEGER REFERENCES authors(id),
    PRIMARY KEY (book_id, author_id)
);
```

---

## How Backend Interacts with Database

### The Flow: Request → Response

```
1. Frontend sends HTTP request
   ↓
2. FastAPI router receives request
   ↓
3. Dependency checks authentication/authorization
   ↓
4. Router calls service (if complex logic needed)
   ↓
5. Service/Router uses supabase_client to query DB
   ↓
6. Supabase client translates to SQL
   ↓
7. PostgreSQL executes SQL query
   ↓
8. Results flow back up the chain
   ↓
9. Pydantic model validates response
   ↓
10. JSON sent back to frontend
```

### Example Flow: User Logs In

**1. Frontend Request**:

```javascript
POST /auth/login
Body: { "email": "alice@example.com", "password": "password123" }
```

**2. Backend Endpoint** (`routers/auth.py`):

```python
@router.post("/login")
async def login(request: LoginRequest):
    # Authenticate with Supabase Auth
    auth_response = await supabase_client.sign_in_with_password(
        request.email,
        request.password
    )
```

**3. SQL Query (Generated by Supabase)**:

```sql
-- Supabase Auth checks credentials
-- Then we fetch user from our table:
SELECT * FROM users WHERE email = 'alice@example.com';
```

**4. Response**:

```json
{
    "access_token": "eyJhbGc...",
    "user": {
        "id": 1,
        "email": "alice@example.com",
        "full_name": "Alice Wonder",
        "role": "member"
    }
}
```

---

## SQL Query Patterns

### 1. **SELECT Queries** (Reading Data)

#### Simple Select:

```python
# Python code
book = await supabase_client.select_one("books", filters={"id": book_id})
```

```sql
-- Generated SQL
SELECT * FROM books WHERE id = 5;
```

#### Select with Joins:

```python
# Python code (in routers/books.py)
authors_response = supabase_client.client.table("book_authors").select(
    "authors(*)"  # Join with authors table
).eq("book_id", book_id).execute()
```

```sql
-- Generated SQL
SELECT authors.*
FROM book_authors
INNER JOIN authors ON book_authors.author_id = authors.id
WHERE book_authors.book_id = 5;
```

#### Select with Pagination:

```python
# Python code
query = supabase_client.client.table("books").select("*", count="exact")
query = query.range(0, 19)  # First 20 rows
response = query.execute()
```

```sql
-- Generated SQL
SELECT * FROM books LIMIT 20 OFFSET 0;
SELECT COUNT(*) FROM books;  -- Separate query for total count
```

#### Select with Filtering:

```python
# Python code
query = supabase_client.client.table("books").select("*")
query = query.ilike("title", f"%{search_term}%")  # Case-insensitive LIKE
query = query.gte("publication_year", 2000)       # Greater than or equal
query = query.eq("language", "English")           # Exact match
```

```sql
-- Generated SQL
SELECT * FROM books
WHERE title ILIKE '%harry%'
  AND publication_year >= 2000
  AND language = 'English';
```

---

### 2. **INSERT Queries** (Creating Data)

#### Single Insert:

```python
# Python code
new_book = await supabase_client.insert("books", {
    "title": "The Great Gatsby",
    "isbn": "9780743273565",
    "publication_year": 1925
})
```

```sql
-- Generated SQL
INSERT INTO books (title, isbn, publication_year, created_at, updated_at)
VALUES ('The Great Gatsby', '9780743273565', 1925, NOW(), NOW())
RETURNING *;
```

#### Bulk Insert:

```python
# Python code
authors = [
    {"name": "J.K. Rowling", "country": "UK"},
    {"name": "Stephen King", "country": "USA"}
]
await supabase_client.insert_many("authors", authors)
```

```sql
-- Generated SQL
INSERT INTO authors (name, country, created_at)
VALUES
  ('J.K. Rowling', 'UK', NOW()),
  ('Stephen King', 'USA', NOW())
RETURNING *;
```

---

### 3. **UPDATE Queries** (Modifying Data)

```python
# Python code
await supabase_client.update(
    "users",
    {"full_name": "Alice Smith", "updated_at": datetime.utcnow()},
    filters={"id": user_id}
)
```

```sql
-- Generated SQL
UPDATE users
SET full_name = 'Alice Smith',
    updated_at = '2025-11-26 10:30:00'
WHERE id = 1
RETURNING *;
```

---

### 4. **DELETE Queries** (Removing Data)

```python
# Python code
await supabase_client.delete("book_copies", filters={"id": copy_id})
```

```sql
-- Generated SQL
DELETE FROM book_copies WHERE id = 42 RETURNING *;
```

---

### 5. **Complex Queries with Multiple Joins**

**Example: Get loan details with user, book, and copy info**

```python
# Python code (in routers/loans.py)
async def _enrich_loan_detail(loan: dict):
    # Get user info
    user = await supabase_client.select_one("users", filters={"id": loan["user_id"]})

    # Get copy and book info
    copy = await supabase_client.select_one("book_copies", filters={"id": loan["copy_id"]})
    book = await supabase_client.select_one("books", filters={"id": copy["book_id"]})

    return {
        **loan,
        "user_name": user["full_name"],
        "book_title": book["title"],
        "copy_number": copy["copy_number"]
    }
```

**Equivalent SQL (if done in one query)**:

```sql
SELECT
    loans.*,
    users.full_name AS user_name,
    users.email AS user_email,
    books.title AS book_title,
    books.isbn AS book_isbn,
    book_copies.copy_number
FROM loans
INNER JOIN users ON loans.user_id = users.id
INNER JOIN book_copies ON loans.copy_id = book_copies.id
INNER JOIN books ON book_copies.book_id = books.id
WHERE loans.id = 1;
```

---

## Example Queries by Feature

### 📚 **1. Catalog/Search**

#### List all books with pagination:

```python
# routers/books.py - list_books()
query = supabase_client.client.table("books").select("*", count="exact")
query = query.range(offset, offset + page_size - 1)
response = query.execute()
```

```sql
SELECT * FROM books
ORDER BY created_at DESC
LIMIT 20 OFFSET 0;
```

#### Search books by title (fuzzy):

```python
# services/search_service.py
query = supabase_client.client.table("books").select("*")
query = query.ilike("title", f"%{search_query}%")
```

```sql
SELECT * FROM books
WHERE title ILIKE '%harry potter%'
LIMIT 20;
```

#### Filter books by genre:

```python
# routers/books.py
genre_books = supabase_client.client.table("book_genres").select("book_id").eq("genre_id", genre_id).execute()
book_ids = [bg["book_id"] for bg in genre_books.data]
query = query.in_("id", book_ids)
```

```sql
-- Step 1: Get book IDs in genre
SELECT book_id FROM book_genres WHERE genre_id = 3;

-- Step 2: Get books with those IDs
SELECT * FROM books WHERE id IN (5, 12, 23, 45, ...);
```

#### Get book with all details (authors, genres, copies):

```python
# routers/books.py - get_book()
book = await supabase_client.select_one("books", filters={"id": book_id})

authors_response = supabase_client.client.table("book_authors").select(
    "authors(*)"
).eq("book_id", book_id).execute()

genres_response = supabase_client.client.table("book_genres").select(
    "genres(*)"
).eq("book_id", book_id).execute()

copies = await supabase_client.select("book_copies", filters={"book_id": book_id})
```

```sql
-- Query 1: Get book
SELECT * FROM books WHERE id = 5;

-- Query 2: Get authors
SELECT authors.*
FROM book_authors
JOIN authors ON book_authors.author_id = authors.id
WHERE book_authors.book_id = 5;

-- Query 3: Get genres
SELECT genres.*
FROM book_genres
JOIN genres ON book_genres.genre_id = genres.id
WHERE book_genres.book_id = 5;

-- Query 4: Get copies
SELECT * FROM book_copies WHERE book_id = 5;
```

---

### 📖 **2. Loans (Checkout/Return)**

#### Get all loans for a user:

```python
# routers/loans.py
query = supabase_client.client.table("loans").select("*")
query = query.eq("user_id", user_id).eq("status", "active")
response = query.execute()
```

```sql
SELECT * FROM loans
WHERE user_id = 1 AND status = 'active'
ORDER BY checkout_date DESC;
```

#### Checkout a book:

```python
# routers/loans.py - checkout_book()
loan_data = {
    "user_id": user_id,
    "copy_id": copy_id,
    "checkout_date": date.today().isoformat(),
    "due_date": (date.today() + timedelta(days=14)).isoformat(),
    "status": "active"
}
new_loan = await supabase_client.insert("loans", loan_data)

# Update copy status
await supabase_client.update(
    "book_copies",
    {"status": "borrowed"},
    filters={"id": copy_id}
)
```

```sql
-- Insert loan
INSERT INTO loans (user_id, copy_id, checkout_date, due_date, status)
VALUES (1, 42, '2025-11-26', '2025-12-10', 'active')
RETURNING *;

-- Update copy
UPDATE book_copies SET status = 'borrowed' WHERE id = 42;
```

#### Return a book:

```python
# routers/loans.py - return_book()
await supabase_client.update(
    "loans",
    {
        "return_date": date.today().isoformat(),
        "status": "returned",
        "returned_to": librarian_id
    },
    filters={"id": loan_id}
)

await supabase_client.update(
    "book_copies",
    {"status": "available"},
    filters={"id": copy_id}
)
```

```sql
-- Update loan
UPDATE loans
SET return_date = '2025-11-26',
    status = 'returned',
    returned_to = 2
WHERE id = 15;

-- Update copy
UPDATE book_copies SET status = 'available' WHERE id = 42;
```

#### Find overdue loans:

```python
# services/fine_service.py
response = supabase_client.client.table("loans").select("*").eq(
    "status", "active"
).lt("due_date", date.today().isoformat()).execute()
```

```sql
SELECT * FROM loans
WHERE status = 'active'
  AND due_date < '2025-11-26';
```

---

### 💰 **3. Fines**

#### Calculate fine for overdue loan:

```python
# services/fine_service.py
async def calculate_overdue_fine(self, loan: dict):
    due_date = datetime.fromisoformat(loan["due_date"]).date()
    days_overdue = (date.today() - due_date).days

    settings = await supabase_client.select("system_settings")
    fine_per_day = settings[0]["fine_per_day"]

    return Decimal(days_overdue) * Decimal(fine_per_day)
```

```sql
-- Get settings
SELECT fine_per_day FROM system_settings LIMIT 1;

-- Calculate: (today - due_date) * fine_per_day in Python
```

#### Create fine for overdue loan:

```python
# services/fine_service.py
fine_data = {
    "user_id": loan["user_id"],
    "loan_id": loan["id"],
    "amount": fine_amount,
    "reason": "Overdue book return",
    "issued_date": date.today().isoformat(),
    "status": "unpaid"
}
await supabase_client.insert("fines", fine_data)
```

```sql
INSERT INTO fines (user_id, loan_id, amount, reason, issued_date, status)
VALUES (1, 15, 7.50, 'Overdue book return', '2025-11-26', 'unpaid')
RETURNING *;
```

#### Get unpaid fines for a user:

```python
# routers/fines.py
fines = await supabase_client.select(
    "fines",
    filters={"user_id": user_id, "status": "unpaid"}
)
```

```sql
SELECT * FROM fines
WHERE user_id = 1 AND status = 'unpaid'
ORDER BY issued_date DESC;
```

---

### 🔖 **4. Reservations**

#### Create reservation:

```python
# routers/reservations.py
reservation_data = {
    "user_id": user_id,
    "book_id": book_id,
    "reservation_date": date.today().isoformat(),
    "status": "active"
}
new_reservation = await supabase_client.insert("reservations", reservation_data)
```

```sql
INSERT INTO reservations (user_id, book_id, reservation_date, status)
VALUES (1, 5, '2025-11-26', 'active')
RETURNING *;
```

#### Check if user already has reservation:

```python
existing = await supabase_client.select_one(
    "reservations",
    filters={"user_id": user_id, "book_id": book_id, "status": "active"}
)
```

```sql
SELECT * FROM reservations
WHERE user_id = 1 AND book_id = 5 AND status = 'active'
LIMIT 1;
```

---

### 👤 **5. User Profile & Genre Preferences**

#### Get user profile with member details:

```python
# routers/users.py - get_current_user()
user = current_user  # From authentication

if user["role"] == "member":
    profile_data = await supabase_client.select_one(
        "member_profiles",
        filters={"user_id": user["id"]}
    )
    user["profile"] = profile_data
```

```sql
-- Get user
SELECT * FROM users WHERE id = 1;

-- Get member profile
SELECT * FROM member_profiles WHERE user_id = 1;
```

#### Get user's genre preferences:

```python
# routers/users.py - get_user_genre_preferences()
response = supabase_client.client.table("user_genre_preferences").select(
    "*, genres(name)"
).eq("user_id", user_id).execute()
```

```sql
SELECT
    user_genre_preferences.*,
    genres.name AS genre_name
FROM user_genre_preferences
JOIN genres ON user_genre_preferences.genre_id = genres.id
WHERE user_genre_preferences.user_id = 1
ORDER BY preference_score DESC;
```

#### Update genre preferences:

```python
# routers/users.py - update_user_genre_preferences()
# Delete existing preferences
await supabase_client.delete(
    "user_genre_preferences",
    filters={"user_id": user_id}
)

# Insert new preferences
preferences_data = [
    {"user_id": user_id, "genre_id": g.genre_id, "preference_score": g.preference_score}
    for g in request.preferences
]
await supabase_client.insert_many("user_genre_preferences", preferences_data)
```

```sql
-- Delete old preferences
DELETE FROM user_genre_preferences WHERE user_id = 1;

-- Insert new preferences
INSERT INTO user_genre_preferences (user_id, genre_id, preference_score)
VALUES
  (1, 3, 9),
  (1, 7, 8),
  (1, 12, 7);
```

---

### 📊 **6. Analytics & Dashboard**

#### Get dashboard stats:

```python
# routers/analytics.py - get_dashboard_stats()
# Count active loans
loans_count_response = supabase_client.client.table("loans")\
    .select("id", count="exact")\
    .eq("user_id", user_id)\
    .eq("status", "active")\
    .execute()

# Count unpaid fines
fines_count_response = supabase_client.client.table("fines")\
    .select("id", count="exact")\
    .eq("user_id", user_id)\
    .eq("status", "unpaid")\
    .execute()
```

```sql
-- Active loans count
SELECT COUNT(*) FROM loans
WHERE user_id = 1 AND status = 'active';

-- Unpaid fines count
SELECT COUNT(*) FROM fines
WHERE user_id = 1 AND status = 'unpaid';

-- Active reservations count
SELECT COUNT(*) FROM reservations
WHERE user_id = 1 AND status = 'active';
```

#### Get recommendations based on genre preferences:

```python
# services/recommendation_service.py
# Get user's top genres
prefs_response = supabase_client.client.table("user_genre_preferences").select(
    "genre_id, preference_score"
).eq("user_id", user_id).order("preference_score", desc=True).limit(3).execute()

# Get books in those genres
for pref in top_genres:
    genre_books = supabase_client.client.table("book_genres").select(
        "book_id"
    ).eq("genre_id", pref["genre_id"]).execute()
```

```sql
-- Get top genre preferences
SELECT genre_id, preference_score
FROM user_genre_preferences
WHERE user_id = 1
ORDER BY preference_score DESC
LIMIT 3;

-- For each genre, get books
SELECT book_genres.book_id
FROM book_genres
WHERE genre_id = 3
LIMIT 10;

-- Then fetch book details
SELECT * FROM books WHERE id IN (...);
```

---

## Advanced Query Patterns

### 1. **Aggregation Queries**

```python
# Count books by genre
response = supabase_client.client.rpc('count_books_by_genre').execute()
```

```sql
-- PostgreSQL function
CREATE OR REPLACE FUNCTION count_books_by_genre()
RETURNS TABLE(genre_name TEXT, book_count BIGINT) AS $$
SELECT
    genres.name AS genre_name,
    COUNT(book_genres.book_id) AS book_count
FROM genres
LEFT JOIN book_genres ON genres.id = book_genres.genre_id
GROUP BY genres.id, genres.name
ORDER BY book_count DESC;
$$ LANGUAGE sql;
```

### 2. **Transaction Queries** (Checkout with validation)

```python
# Multiple queries in sequence (pseudo-transaction)
# 1. Check if copy is available
copy = await supabase_client.select_one("book_copies", filters={"id": copy_id})
if copy["status"] != "available":
    raise HTTPException(400, "Copy not available")

# 2. Check user's active loans count
active_loans = await supabase_client.select(
    "loans",
    filters={"user_id": user_id, "status": "active"}
)
if len(active_loans) >= MAX_LOANS:
    raise HTTPException(400, "Max loans reached")

# 3. Create loan
loan = await supabase_client.insert("loans", loan_data)

# 4. Update copy status
await supabase_client.update("book_copies", {"status": "borrowed"}, filters={"id": copy_id})
```

---

## Query Optimization Tips

### 1. **Use Indexes**

-   Foreign keys automatically indexed
-   Add indexes for frequently queried columns
-   Use GIN indexes for text search

### 2. **Pagination**

-   Always use `LIMIT` and `OFFSET` for large result sets
-   Use `count="exact"` only when needed (it's an extra query)

### 3. **Eager Loading**

-   Fetch related data in one query when possible
-   Use Supabase's join syntax: `.select("*, authors(*)")`

### 4. **Avoid N+1 Queries**

**Bad**:

```python
for book in books:
    authors = await get_authors(book["id"])  # Separate query per book
```

**Good**:

```python
book_ids = [b["id"] for b in books]
all_authors = await get_authors_for_books(book_ids)  # One query
```

---

## Summary

### Key Takeaways for Your Sir:

1. **Architecture**: 3-layer (Router → Service → Database)
2. **No Traditional ORM**: We use Supabase Python client (generates SQL)
3. **Pydantic Models**: For data validation, not DB models
4. **Search Indices**: pg_trgm for fuzzy search, B-tree for exact matches
5. **Common Query Patterns**:
    - SELECT with joins for related data
    - INSERT for creating records
    - UPDATE for modifying records
    - Complex queries with multiple tables for features like loans

### SQL Query Types Used:

-   ✅ SELECT (read data)
-   ✅ INSERT (create records)
-   ✅ UPDATE (modify records)
-   ✅ DELETE (remove records)
-   ✅ JOIN (combine tables)
-   ✅ WHERE (filter)
-   ✅ ORDER BY (sort)
-   ✅ LIMIT/OFFSET (pagination)
-   ✅ COUNT (aggregation)
-   ✅ ILIKE (fuzzy search)

### Database Features Used:

-   ✅ Primary Keys (SERIAL)
-   ✅ Foreign Keys (REFERENCES)
-   ✅ Unique Constraints
-   ✅ Check Constraints
-   ✅ Default Values
-   ✅ Timestamps (created_at, updated_at)
-   ✅ Indexes (B-tree, GIN)
-   ✅ Many-to-Many relationships (junction tables)
