# BookZone Library Management System

A comprehensive, production-like library management system built with FastAPI, React, and Supabase for a DBMS course project.

## 🎯 Project Overview

BookZone is a full-stack web application that demonstrates:

-   Modern authentication with Supabase Auth
-   Role-based access control (Admin, Librarian, Member)
-   Advanced book search with fuzzy matching
-   Loan management with automated fine calculation
-   Reservation system for unavailable books
-   Personalized book recommendations
-   Analytics and trending books dashboard

## 🛠️ Tech Stack

### Backend

-   **FastAPI** - Modern Python web framework
-   **Supabase** - Managed PostgreSQL database with authentication
-   **Pydantic** - Data validation and serialization
-   **RapidFuzz** - Fuzzy text search

### Frontend

-   **React 18** with TypeScript
-   **Vite** - Fast build tool
-   **React Router** - Client-side routing
-   **Supabase JS** - Frontend auth integration

### Database

-   **PostgreSQL** (via Supabase)
-   **pg_trgm** extension for trigram matching
-   Single `db/schema.sql` file for easy deployment

## 📁 Project Structure

```
BookZone/
├── backend/              # FastAPI application
│   ├── main.py          # Application entry point
│   ├── config.py        # Configuration and settings
│   ├── supabase_client.py  # Database client wrapper
│   ├── dependencies.py  # Auth dependencies
│   ├── routers/         # API route handlers (auth, users, books, copies, loans, reservations, fines, analytics)
│   ├── services/        # Business logic (search, fines, recommendations)
│   ├── schemas/         # Pydantic models
│   └── requirements.txt # Python dependencies
├── frontend/            # React + TypeScript application
│   ├── src/
│   │   ├── components/  # Reusable components (Navbar, ProtectedRoute)
│   │   ├── contexts/    # React contexts (AuthContext)
│   │   ├── pages/       # Page components (Home, Login, Register, Catalog, Search, Dashboards)
│   │   ├── services/    # API clients (api.ts, supabase.ts)
│   │   ├── styles/      # Global styles (global.css)
│   │   ├── types/       # TypeScript type definitions
│   │   ├── App.tsx      # Root component with routing
│   │   └── main.tsx     # Entry point
│   ├── index.html       # HTML template
│   ├── package.json     # Node dependencies
│   ├── vite.config.ts   # Vite configuration
│   └── tsconfig.json    # TypeScript configuration
├── frontend/            # React application
│   └── src/
├── db/
│   ├── schema.sql       # Complete database schema
│   └── db.md           # Database documentation
├── scripts/
│   └── seed.py         # Database seeding script
├── claude.md           # Technical documentation
├── .env.example        # Environment template
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## 🚀 Getting Started

### Prerequisites

-   **Python 3.10+**
-   **Node.js 18+**
-   **Supabase Account** (free tier works)

### 1. Supabase Setup

1. Create a new project at [supabase.com](https://supabase.com)
2. Navigate to **Project Settings → API**
3. Copy the following credentials:

    - **Project URL** (e.g., `https://abcxyz.supabase.co`)
    - **anon public** key (for frontend)
    - **service_role** key (for backend - **keep secret!**)

4. Go to **SQL Editor** and run the contents of `db/schema.sql`
5. Verify tables were created in **Table Editor**

### 2. Backend Setup

```powershell
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file from example
Copy-Item ..\.env.example .env

# Edit .env file with your Supabase credentials
notepad .env
```

**Required environment variables in `.env`:**

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-role-key-here
SUPABASE_ANON_KEY=your-anon-key-here
SECRET_KEY=any-random-secret-string-for-jwt
APP_ENV=development
```

```powershell
# Run database seed to create sample data
python ..\scripts\seed.py

# Start FastAPI development server
uvicorn main:app --reload --port 8000
```

Backend will be available at:

-   **API:** http://localhost:8000
-   **Interactive Docs:** http://localhost:8000/docs
-   **ReDoc:** http://localhost:8000/redoc

### 3. Frontend Setup

```powershell
# Open new terminal and navigate to frontend
cd frontend

# Install dependencies
npm install

# Create .env file
Copy-Item .env.example .env

# Edit .env file with your Supabase credentials
# VITE_API_URL=http://localhost:8000/api/v1
# VITE_SUPABASE_URL=https://your-project.supabase.co
# VITE_SUPABASE_ANON_KEY=your-anon-key-here

# Start development server
npm run dev
```

Frontend will be available at: **http://localhost:5173**

### 4. Default Login Credentials (After Seeding)

-   **Admin:** `admin@bookzone.edu` / `Admin@123`
-   **Librarian:** `librarian@bookzone.edu` / `Librarian@123`
-   **Member:** `member@bookzone.edu` / `Member@123`

## 📚 Key Features

### For Members

-   ✅ Browse and search book catalog with fuzzy search
-   ✅ Filter by genre, author, publication year
-   ✅ View book details and availability
-   ✅ Checkout available books
-   ✅ Renew loans (up to 2 times)
-   ✅ Place reservations on borrowed books
-   ✅ View loan history and active loans
-   ✅ View and pay fines
-   ✅ Get personalized book recommendations
-   ✅ Update profile and reading preferences

### For Librarians

-   ✅ All member features
-   ✅ Add new books to catalog
-   ✅ Manage physical book copies
-   ✅ Process checkouts and returns
-   ✅ Mark fines as paid
-   ✅ View all loans and reservations
-   ✅ Access library analytics

### For Admins

-   ✅ All librarian features
-   ✅ Create librarian and admin accounts
-   ✅ Change user roles
-   ✅ Activate/deactivate user accounts
-   ✅ Delete books from catalog
-   ✅ Waive fines
-   ✅ Manage system settings
-   ✅ View comprehensive statistics

## 🔍 Search & Recommendations

### Fuzzy Search

-   Uses PostgreSQL trigram matching (`pg_trgm`)
-   Application-level ranking with RapidFuzz
-   Searches across book titles and author names
-   Handles typos and partial matches

### Personalized Recommendations

-   Based on user's genre preferences
-   Combines with trending books data
-   Excludes already-borrowed books
-   Updates dynamically based on library activity

## 📖 API Documentation

Complete API documentation is available at:

-   **Swagger UI:** http://localhost:8000/docs (interactive)
-   **ReDoc:** http://localhost:8000/redoc (alternative view)
-   **Technical Docs:** See `claude.md` for detailed endpoint descriptions

### Main API Endpoints

```
POST   /api/v1/auth/register        # Public registration
POST   /api/v1/auth/login           # User login
GET    /api/v1/users/me             # Current user profile

GET    /api/v1/books                # List books (with filters)
GET    /api/v1/books/{id}           # Book details
POST   /api/v1/books                # Add book (librarian+)

POST   /api/v1/loans                # Checkout book
POST   /api/v1/loans/{id}/return    # Return book
POST   /api/v1/loans/{id}/renew     # Renew loan

GET    /api/v1/analytics/trending   # Trending books
GET    /api/v1/analytics/recommended-for-me  # Personal recommendations
```

## 🗄️ Database Schema

The database consists of these main tables:

-   **users** - User accounts linked to Supabase Auth via `auth_user_id`
-   **member_profiles** - Extended member information
-   **books** - Book catalog entries
-   **book_copies** - Physical book copies
-   **authors** & **genres** - Book metadata
-   **loans** - Checkout records
-   **reservations** - Book holds
-   **fines** - Overdue fines and payments
-   **system_settings** - Configurable app settings

See `db/db.md` for detailed table descriptions.

## 🧪 Testing

### Manual Testing

1. **Registration Flow:**

    - Visit http://localhost:5173
    - Click "Register" and create a new account
    - Verify auto-login after registration

2. **Book Search:**

    - Try fuzzy search: "harey poter" should find "Harry Potter"
    - Test filters: genre, author, year range

3. **Loan Workflow:**

    - Search for a book
    - Click "Checkout" on available copy
    - View in "My Loans" section
    - Try renewing (librarian must process return)

4. **Admin Functions:**
    - Login as admin
    - Create a librarian account
    - Change user roles
    - View system statistics

### API Testing

Use the interactive API docs at http://localhost:8000/docs to test endpoints directly.

## 📝 Development Notes

### Adding New Features

1. Update `db/schema.sql` if database changes needed
2. Create/update Pydantic schemas in `backend/schemas/`
3. Add business logic in `backend/services/`
4. Create router endpoints in `backend/routers/`
5. Register router in `backend/main.py`
6. **Update `claude.md`** with changes
7. Build frontend components and pages

### Code Style

-   **Backend:** Follow PEP 8 style guide
-   **Frontend:** Use ESLint and Prettier
-   **Comments:** Explain non-obvious choices
-   **Docstrings:** Use for all public functions

### Database Migrations

For this academic project, schema changes are made by:

1. Updating `db/schema.sql`
2. Re-running the SQL in Supabase SQL Editor
3. Running seed script if needed

For production, use Alembic or similar migration tool.

## 🔒 Security Considerations

### Current Setup (Development)

-   Service role key used by backend only
-   Anon key used by frontend for auth
-   JWT tokens for API authentication
-   Role-based access control in application

### For Production Deployment

-   Enable Row Level Security (RLS) in Supabase
-   Use environment-specific secrets management
-   Enable HTTPS only
-   Add rate limiting
-   Implement CSRF protection
-   Regular security audits

## 🎓 Course Information

**Project:** Library Management System  
**Course:** Database Management Systems (DBMS)  
**Technologies:** FastAPI, React, Supabase, PostgreSQL  
**Features:** Auth, RBAC, Search, Analytics, Recommendations

## 📄 Documentation Files

-   **`claude.md`** - Living technical documentation (update frequently!)
-   **`db/db.md`** - Database schema explanations
-   **`db/schema.sql`** - Complete database schema
-   **This README** - Setup and usage instructions

## 🤝 Contributing

This is an academic project, but improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Update documentation
5. Submit a pull request

## 📞 Support

For issues or questions:

1. Check `claude.md` for technical details
2. Review API docs at `/docs`
3. Check Supabase logs for database errors
4. Review browser console for frontend issues

## 📜 License

This project is for educational purposes as part of a DBMS course.

---

**Built with ❤️ for learning Database Management Systems**

Last Updated: November 25, 2025
