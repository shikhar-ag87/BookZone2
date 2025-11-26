"""
Quick script to check what's in the database.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from supabase import create_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv(Path(__file__).parent.parent / "backend" / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

print("=" * 80)
print("USERS")
print("=" * 80)
users = supabase.table("users").select("id, email, full_name, role, auth_user_id").execute()
for user in users.data:
    print(f"ID: {user['id']}, Email: {user['email']}, Name: {user['full_name']}, Role: {user['role']}")
    print(f"  Auth User ID: {user['auth_user_id']}")

print("\n" + "=" * 80)
print("RESERVATIONS")
print("=" * 80)
reservations = supabase.table("reservations").select("id, user_id, book_id, status, reservation_date").execute()
if reservations.data:
    for res in reservations.data:
        # Get user info
        user = next((u for u in users.data if u['id'] == res['user_id']), None)
        user_email = user['email'] if user else 'Unknown'
        print(f"ID: {res['id']}, User ID: {res['user_id']} ({user_email}), Book ID: {res['book_id']}, Status: {res['status']}")
else:
    print("No reservations found!")

print("\n" + "=" * 80)
print("LOANS")
print("=" * 80)
loans = supabase.table("loans").select("id, user_id, copy_id, status, checkout_date").execute()
if loans.data:
    for loan in loans.data:
        user = next((u for u in users.data if u['id'] == loan['user_id']), None)
        user_email = user['email'] if user else 'Unknown'
        print(f"ID: {loan['id']}, User ID: {loan['user_id']} ({user_email}), Copy ID: {loan['copy_id']}, Status: {loan['status']}")
else:
    print("No loans found!")

print("\n" + "=" * 80)
print("AUTH USERS IN SUPABASE AUTH")
print("=" * 80)
try:
    # Note: This might not work with service role key
    auth_users = supabase.auth.admin.list_users()
    for auth_user in auth_users:
        print(f"Auth ID: {auth_user.id}, Email: {auth_user.email}")
        # Find matching user in our users table
        matching_user = next((u for u in users.data if u['auth_user_id'] == str(auth_user.id)), None)
        if matching_user:
            print(f"  -> Maps to User ID: {matching_user['id']}, Role: {matching_user['role']}")
        else:
            print(f"  -> NO MATCHING USER IN USERS TABLE!")
except Exception as e:
    print(f"Could not list auth users: {e}")
