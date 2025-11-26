"""
Create a reservation for admin to test filtering.
"""
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from supabase import create_client
from dotenv import load_dotenv

# Load environment variables
load_dotenv(Path(__file__).parent.parent / "backend" / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Create a reservation for admin (user_id=1) for book_id=1
reservation_data = {
    "user_id": 1,  # Admin
    "book_id": 1,
    "status": "active",
    "reservation_date": datetime.now().isoformat(),
    "expiry_date": (datetime.now() + timedelta(days=3)).isoformat(),
    "notified": False
}

result = supabase.table("reservations").insert(reservation_data).execute()
print(f"Created reservation for admin: {result.data}")

# Create another reservation for librarian (user_id=2)
reservation_data2 = {
    "user_id": 2,  # Librarian
    "book_id": 2,
    "status": "active",
    "reservation_date": datetime.now().isoformat(),
    "expiry_date": (datetime.now() + timedelta(days=3)).isoformat(),
    "notified": False
}

result2 = supabase.table("reservations").insert(reservation_data2).execute()
print(f"Created reservation for librarian: {result2.data}")

print("\nNow:")
print("- Admin should see 1 reservation (their own) when logged in as admin")
print("- Librarian should see 1 reservation (their own) when logged in as librarian")  
print("- Member should see 2 reservations (their own)")
print("- Admin/Librarian in their dashboard should see ALL 4 reservations as system stats")
