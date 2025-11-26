"""
Fine calculation and management service.
Handles automated fine generation for overdue books.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import List, Dict, Any, Optional
import logging

from supabase_client import supabase_client

logger = logging.getLogger(__name__)


class FineService:
    """
    Service for calculating and managing library fines.
    """
    
    async def get_system_settings(self) -> Dict[str, str]:
        """Get all system settings as a dictionary."""
        try:
            response = await supabase_client.select("system_settings")
            return {setting["key"]: setting["value"] for setting in response}
        except Exception as e:
            logger.error(f"Error getting system settings: {e}")
            # Return defaults if settings can't be loaded
            return {
                "fine_per_day": "0.50",
                "loan_period_days": "14",
                "max_books_per_member": "5",
                "max_renewals": "2"
            }
    
    async def calculate_overdue_fine(self, loan: Dict[str, Any]) -> Decimal:
        """
        Calculate fine for an overdue loan.
        
        Args:
            loan: Loan record with due_date
        
        Returns:
            Fine amount as Decimal
        """
        settings = await self.get_system_settings()
        fine_per_day = Decimal(settings.get("fine_per_day", "0.50"))
        
        due_date = loan["due_date"]
        if isinstance(due_date, str):
            due_date = datetime.fromisoformat(due_date).date()
        
        today = date.today()
        
        if today <= due_date:
            return Decimal("0.00")
        
        days_overdue = (today - due_date).days
        return Decimal(days_overdue) * fine_per_day
    
    async def process_overdue_loans(self) -> int:
        """
        Check all active loans and create fines for overdue items.
        This should be run daily via a scheduled task.
        
        Returns:
            Number of fines created
        """
        try:
            # Get all active loans that are overdue
            today = date.today().isoformat()
            
            response = supabase_client.client.table("loans").select("*").eq(
                "status", "active"
            ).lt("due_date", today).execute()
            
            overdue_loans = response.data or []
            fines_created = 0
            
            for loan in overdue_loans:
                # Check if fine already exists for this loan
                existing_fine = await supabase_client.select_one(
                    "fines",
                    filters={"loan_id": loan["id"], "status": "unpaid"}
                )
                
                if not existing_fine:
                    # Calculate fine amount
                    fine_amount = await self.calculate_overdue_fine(loan)
                    
                    if fine_amount > 0:
                        # Create fine record
                        fine_data = {
                            "user_id": loan["user_id"],
                            "loan_id": loan["id"],
                            "amount": float(fine_amount),
                            "reason": f"Overdue book fine",
                            "status": "unpaid",
                            "issued_date": date.today().isoformat(),
                            "created_at": datetime.utcnow().isoformat(),
                            "updated_at": datetime.utcnow().isoformat()
                        }
                        
                        await supabase_client.insert("fines", fine_data)
                        fines_created += 1
                
                # Update loan status to overdue
                if loan["status"] != "overdue":
                    await supabase_client.update(
                        "loans",
                        {
                            "status": "overdue",
                            "updated_at": datetime.utcnow().isoformat()
                        },
                        {"id": loan["id"]}
                    )
            
            logger.info(f"Processed overdue loans: {fines_created} fines created")
            return fines_created
        
        except Exception as e:
            logger.error(f"Error processing overdue loans: {e}")
            return 0
    
    async def get_user_fine_summary(self, user_id: int) -> Dict[str, Any]:
        """
        Get summary of fines for a user.
        
        Returns:
            Dictionary with fine statistics
        """
        try:
            fines = await supabase_client.select(
                "fines",
                filters={"user_id": user_id}
            )
            
            total_fines = len(fines)
            unpaid_fines = [f for f in fines if f["status"] == "unpaid"]
            paid_fines = [f for f in fines if f["status"] == "paid"]
            waived_fines = [f for f in fines if f["status"] == "waived"]
            
            total_unpaid_amount = sum(f["amount"] for f in unpaid_fines)
            
            return {
                "user_id": user_id,
                "total_fines": total_fines,
                "unpaid_fines": len(unpaid_fines),
                "total_unpaid_amount": float(total_unpaid_amount),
                "paid_fines": len(paid_fines),
                "waived_fines": len(waived_fines)
            }
        
        except Exception as e:
            logger.error(f"Error getting fine summary: {e}")
            return {
                "user_id": user_id,
                "total_fines": 0,
                "unpaid_fines": 0,
                "total_unpaid_amount": 0.0,
                "paid_fines": 0,
                "waived_fines": 0
            }
    
    async def can_user_checkout(self, user_id: int) -> tuple[bool, Optional[str]]:
        """
        Check if user can checkout books (no blocking fines).
        
        Returns:
            Tuple of (can_checkout: bool, reason: Optional[str])
        """
        try:
            summary = await self.get_user_fine_summary(user_id)
            
            # Block if user has unpaid fines over $10
            if summary["total_unpaid_amount"] > 10.0:
                return False, f"Outstanding fines: ${summary['total_unpaid_amount']:.2f}. Please pay fines to checkout books."
            
            return True, None
        
        except Exception as e:
            logger.error(f"Error checking user checkout eligibility: {e}")
            return True, None  # Don't block on error


# Global fine service instance
fine_service = FineService()
