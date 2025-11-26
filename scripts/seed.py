"""
Database seeding script for BookZone Library Management System.
Creates initial data including admin user, sample books, and test data.

Usage:
    python scripts/seed.py

Requirements:
    - Database schema must be already created (run db/schema.sql first)
    - Environment variables must be set (.env file)
"""
import sys
import os
from pathlib import Path
from datetime import datetime, date, timedelta
import asyncio

# Add backend directory to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from supabase_client import supabase_client
from config import settings

print("BookZone Database Seeding Script")
print("=" * 50)


async def create_admin_user():
    """Create default admin user."""
    print("\n1. Creating admin user...")
    
    try:
        # Check if admin already exists
        existing = await supabase_client.select_one("users", filters={"email": "admin@bookzone.edu"})
        if existing:
            print("   ✓ Admin user already exists")
            return existing["id"]
        
        # Create in Supabase Auth
        auth_user = await supabase_client.create_auth_user(
            email="admin@bookzone.edu",
            password="Admin@123"
        )
        
        # Create in database
        user_data = {
            "auth_user_id": auth_user["id"],
            "email": "admin@bookzone.edu",
            "full_name": "Admin User",
            "role": "admin",
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        user = await supabase_client.insert("users", user_data)
        print(f"   ✓ Admin user created: admin@bookzone.edu / Admin@123")
        return user["id"]
    
    except Exception as e:
        print(f"   ✗ Error creating admin: {e}")
        return None


async def create_librarian_user():
    """Create default librarian user."""
    print("\n2. Creating librarian user...")
    
    try:
        existing = await supabase_client.select_one("users", filters={"email": "librarian@bookzone.edu"})
        if existing:
            print("   ✓ Librarian user already exists")
            return existing["id"]
        
        auth_user = await supabase_client.create_auth_user(
            email="librarian@bookzone.edu",
            password="Librarian@123"
        )
        
        user_data = {
            "auth_user_id": auth_user["id"],
            "email": "librarian@bookzone.edu",
            "full_name": "Librarian User",
            "role": "librarian",
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        user = await supabase_client.insert("users", user_data)
        print(f"   ✓ Librarian user created: librarian@bookzone.edu / Librarian@123")
        return user["id"]
    
    except Exception as e:
        print(f"   ✗ Error creating librarian: {e}")
        return None


async def create_member_user():
    """Create default member user."""
    print("\n3. Creating member user...")
    
    try:
        existing = await supabase_client.select_one("users", filters={"email": "member@bookzone.edu"})
        if existing:
            print("   ✓ Member user already exists")
            return existing["id"]
        
        auth_user = await supabase_client.create_auth_user(
            email="member@bookzone.edu",
            password="Member@123"
        )
        
        user_data = {
            "auth_user_id": auth_user["id"],
            "email": "member@bookzone.edu",
            "full_name": "Member User",
            "role": "member",
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        user = await supabase_client.insert("users", user_data)
        
        # Create member profile
        profile_data = {
            "user_id": user["id"],
            "phone": "+1-555-0100",
            "address": "123 Library St, Booktown, BK 12345",
            "membership_date": date.today().isoformat(),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        await supabase_client.insert("member_profiles", profile_data)
        
        print(f"   ✓ Member user created: member@bookzone.edu / Member@123")
        return user["id"]
    
    except Exception as e:
        print(f"   ✗ Error creating member: {e}")
        return None


async def create_genres():
    """Create sample genres."""
    print("\n4. Creating genres...")
    
    genres_data = [
        {"name": "Fiction", "description": "Literary works of imagination"},
        {"name": "Non-Fiction", "description": "Factual and informative works"},
        {"name": "Science Fiction", "description": "Speculative fiction based on science"},
        {"name": "Mystery", "description": "Crime and detective stories"},
        {"name": "Romance", "description": "Love and relationship stories"},
        {"name": "Thriller", "description": "Suspenseful and exciting stories"},
        {"name": "Fantasy", "description": "Magical and imaginary worlds"},
        {"name": "Biography", "description": "Life stories of real people"},
        {"name": "History", "description": "Historical events and periods"},
        {"name": "Science", "description": "Scientific knowledge and discoveries"},
        {"name": "Self-Help", "description": "Personal development and improvement"},
        {"name": "Children", "description": "Books for young readers"}
    ]
    
    created_count = 0
    genre_ids = {}
    
    for genre_data in genres_data:
        try:
            existing = await supabase_client.select_one("genres", filters={"name": genre_data["name"]})
            if not existing:
                genre_data["created_at"] = datetime.utcnow().isoformat()
                genre = await supabase_client.insert("genres", genre_data)
                genre_ids[genre_data["name"]] = genre["id"]
                created_count += 1
            else:
                genre_ids[genre_data["name"]] = existing["id"]
        except Exception as e:
            print(f"   ✗ Error creating genre {genre_data['name']}: {e}")
    
    print(f"   ✓ Created {created_count} genres (total: {len(genre_ids)})")
    return genre_ids


async def create_authors():
    """Create sample authors."""
    print("\n5. Creating authors...")
    
    authors_data = [
        {"name": "J.K. Rowling", "country": "United Kingdom", "birth_year": 1965},
        {"name": "George Orwell", "country": "United Kingdom", "birth_year": 1903},
        {"name": "Agatha Christie", "country": "United Kingdom", "birth_year": 1890},
        {"name": "Isaac Asimov", "country": "United States", "birth_year": 1920},
        {"name": "Jane Austen", "country": "United Kingdom", "birth_year": 1775},
        {"name": "Stephen King", "country": "United States", "birth_year": 1947},
        {"name": "J.R.R. Tolkien", "country": "United Kingdom", "birth_year": 1892},
        {"name": "Arthur Conan Doyle", "country": "United Kingdom", "birth_year": 1859},
        {"name": "Ernest Hemingway", "country": "United States", "birth_year": 1899},
        {"name": "Mark Twain", "country": "United States", "birth_year": 1835}
    ]
    
    created_count = 0
    author_ids = {}
    
    for author_data in authors_data:
        try:
            existing = await supabase_client.select_one("authors", filters={"name": author_data["name"]})
            if not existing:
                author_data["created_at"] = datetime.utcnow().isoformat()
                author = await supabase_client.insert("authors", author_data)
                author_ids[author_data["name"]] = author["id"]
                created_count += 1
            else:
                author_ids[author_data["name"]] = existing["id"]
        except Exception as e:
            print(f"   ✗ Error creating author {author_data['name']}: {e}")
    
    print(f"   ✓ Created {created_count} authors (total: {len(author_ids)})")
    return author_ids


async def create_books(genre_ids, author_ids):
    """Create sample books."""
    print("\n6. Creating books...")
    
    books_data = [
        {
            "isbn": "978-0439708180",
            "title": "Harry Potter and the Sorcerer's Stone",
            "description": "A young wizard's journey begins at Hogwarts School of Witchcraft and Wizardry.",
            "publisher": "Scholastic",
            "publication_year": 1997,
            "language": "English",
            "page_count": 309,
            "authors": ["J.K. Rowling"],
            "genres": ["Fantasy", "Fiction", "Children"]
        },
        {
            "isbn": "978-0451524935",
            "title": "1984",
            "description": "A dystopian social science fiction novel set in a totalitarian society.",
            "publisher": "Signet Classic",
            "publication_year": 1949,
            "language": "English",
            "page_count": 328,
            "authors": ["George Orwell"],
            "genres": ["Fiction", "Science Fiction"]
        },
        {
            "isbn": "978-0062073488",
            "title": "Murder on the Orient Express",
            "description": "A classic whodunit mystery featuring detective Hercule Poirot.",
            "publisher": "William Morrow",
            "publication_year": 1934,
            "language": "English",
            "page_count": 256,
            "authors": ["Agatha Christie"],
            "genres": ["Mystery", "Fiction"]
        },
        {
            "isbn": "978-0553293357",
            "title": "Foundation",
            "description": "The first book in Isaac Asimov's Foundation series.",
            "publisher": "Spectra",
            "publication_year": 1951,
            "language": "English",
            "page_count": 255,
            "authors": ["Isaac Asimov"],
            "genres": ["Science Fiction", "Fiction"]
        },
        {
            "isbn": "978-0141439518",
            "title": "Pride and Prejudice",
            "description": "A romantic novel of manners following Elizabeth Bennet.",
            "publisher": "Penguin Classics",
            "publication_year": 1813,
            "language": "English",
            "page_count": 432,
            "authors": ["Jane Austen"],
            "genres": ["Romance", "Fiction"]
        },
        {
            "isbn": "978-0307743657",
            "title": "The Shining",
            "description": "A horror novel about a family's winter at an isolated hotel.",
            "publisher": "Doubleday",
            "publication_year": 1977,
            "language": "English",
            "page_count": 447,
            "authors": ["Stephen King"],
            "genres": ["Thriller", "Fiction"]
        },
        {
            "isbn": "978-0618640157",
            "title": "The Lord of the Rings",
            "description": "An epic high-fantasy novel set in Middle-earth.",
            "publisher": "Houghton Mifflin",
            "publication_year": 1954,
            "language": "English",
            "page_count": 1178,
            "authors": ["J.R.R. Tolkien"],
            "genres": ["Fantasy", "Fiction"]
        },
        {
            "isbn": "978-0143105428",
            "title": "The Adventures of Sherlock Holmes",
            "description": "A collection of detective stories featuring Sherlock Holmes.",
            "publisher": "Penguin Classics",
            "publication_year": 1892,
            "language": "English",
            "page_count": 307,
            "authors": ["Arthur Conan Doyle"],
            "genres": ["Mystery", "Fiction"]
        }
    ]
    
    created_count = 0
    book_ids = []
    
    for book_data in books_data:
        try:
            # Check if book exists
            existing = await supabase_client.select_one("books", filters={"isbn": book_data["isbn"]})
            
            if not existing:
                # Extract authors and genres
                author_names = book_data.pop("authors", [])
                genre_names = book_data.pop("genres", [])
                
                # Create book
                book_data["created_at"] = datetime.utcnow().isoformat()
                book_data["updated_at"] = datetime.utcnow().isoformat()
                book = await supabase_client.insert("books", book_data)
                
                # Link authors
                for author_name in author_names:
                    if author_name in author_ids:
                        await supabase_client.insert("book_authors", {
                            "book_id": book["id"],
                            "author_id": author_ids[author_name]
                        })
                
                # Link genres
                for genre_name in genre_names:
                    if genre_name in genre_ids:
                        await supabase_client.insert("book_genres", {
                            "book_id": book["id"],
                            "genre_id": genre_ids[genre_name]
                        })
                
                book_ids.append(book["id"])
                created_count += 1
            else:
                book_ids.append(existing["id"])
        
        except Exception as e:
            print(f"   ✗ Error creating book: {e}")
    
    print(f"   ✓ Created {created_count} books (total: {len(book_ids)})")
    return book_ids


async def create_book_copies(book_ids):
    """Create physical copies for books."""
    print("\n7. Creating book copies...")
    
    created_count = 0
    
    for i, book_id in enumerate(book_ids):
        # Create 2-3 copies per book
        num_copies = 2 if i % 2 == 0 else 3
        
        for copy_num in range(1, num_copies + 1):
            try:
                copy_number = f"B{book_id:04d}-C{copy_num:03d}"
                
                # Check if copy exists
                existing = await supabase_client.select_one("book_copies", filters={"copy_number": copy_number})
                
                if not existing:
                    copy_data = {
                        "book_id": book_id,
                        "copy_number": copy_number,
                        "condition": "good" if copy_num <= 2 else "excellent",
                        "status": "available",
                        "location": f"Shelf-{(i % 10) + 1}-{(copy_num % 5) + 1}",
                        "acquisition_date": date.today().isoformat(),
                        "created_at": datetime.utcnow().isoformat(),
                        "updated_at": datetime.utcnow().isoformat()
                    }
                    await supabase_client.insert("book_copies", copy_data)
                    created_count += 1
            
            except Exception as e:
                print(f"   ✗ Error creating copy: {e}")
    
    print(f"   ✓ Created {created_count} book copies")


async def main():
    """Main seeding function."""
    try:
        print(f"\nConnecting to Supabase: {settings.supabase_url}")
        print("=" * 50)
        
        # Create users
        admin_id = await create_admin_user()
        librarian_id = await create_librarian_user()
        member_id = await create_member_user()
        
        # Create metadata
        genre_ids = await create_genres()
        author_ids = await create_authors()
        
        # Create books and copies
        book_ids = await create_books(genre_ids, author_ids)
        await create_book_copies(book_ids)
        
        print("\n" + "=" * 50)
        print("✓ Database seeding completed successfully!")
        print("\nDefault credentials:")
        print("  Admin:     admin@bookzone.edu / Admin@123")
        print("  Librarian: librarian@bookzone.edu / Librarian@123")
        print("  Member:    member@bookzone.edu / Member@123")
        print("\nYou can now start the FastAPI server:")
        print("  cd backend")
        print("  uvicorn main:app --reload")
        print("=" * 50)
    
    except Exception as e:
        print(f"\n✗ Seeding failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
