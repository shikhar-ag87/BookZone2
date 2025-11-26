"""
Supabase client wrapper for BookZone.
Provides a centralized interface to interact with Supabase database and auth.
"""
from supabase import create_client, Client
from typing import Optional, Dict, Any, List
from config import settings
import logging

logger = logging.getLogger(__name__)


class SupabaseClient:
    """
    Wrapper around Supabase Python client.
    Uses service role key for server-side operations with full access.
    """
    
    def __init__(self):
        """Initialize Supabase client with service role key."""
        self.client: Client = create_client(
            settings.supabase_url,
            settings.supabase_service_role_key
        )
        logger.info("Supabase client initialized")
    
    # ==================== AUTH OPERATIONS ====================
    
    async def create_auth_user(self, email: str, password: str) -> Dict[str, Any]:
        """
        Create a new user in Supabase Auth.
        Returns the auth user object with UUID.
        """
        try:
            response = self.client.auth.admin.create_user({
                "email": email,
                "password": password,
                "email_confirm": True  # Auto-confirm email for this project
            })
            return response.user.model_dump() if response.user else {}
        except Exception as e:
            logger.error(f"Error creating auth user: {e}")
            raise
    
    async def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify a JWT token and return the user data.
        """
        try:
            response = self.client.auth.get_user(token)
            return response.user.model_dump() if response.user else None
        except Exception as e:
            logger.error(f"Token verification failed: {e}")
            return None
    
    async def sign_in_with_password(self, email: str, password: str) -> Dict[str, Any]:
        """
        Sign in user with email and password.
        Returns session with access token.
        """
        try:
            response = self.client.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            return {
                "access_token": response.session.access_token if response.session else None,
                "refresh_token": response.session.refresh_token if response.session else None,
                "user": response.user.model_dump() if response.user else None
            }
        except Exception as e:
            logger.error(f"Sign in failed: {e}")
            raise
    
    # ==================== DATABASE OPERATIONS ====================
    
    async def query(self, table: str) -> Any:
        """
        Start a query on a table.
        Returns a query builder for chaining.
        """
        return self.client.table(table)
    
    async def insert(self, table: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Insert a single row into a table.
        """
        try:
            response = self.client.table(table).insert(data).execute()
            return response.data[0] if response.data else {}
        except Exception as e:
            logger.error(f"Insert failed on {table}: {e}")
            raise
    
    async def insert_many(self, table: str, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Insert multiple rows into a table.
        """
        try:
            response = self.client.table(table).insert(data).execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Bulk insert failed on {table}: {e}")
            raise
    
    async def select(
        self,
        table: str,
        columns: str = "*",
        filters: Optional[Dict[str, Any]] = None,
        order_by: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Select rows from a table with optional filtering, ordering, and pagination.
        """
        try:
            query = self.client.table(table).select(columns)
            
            # Apply filters
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            # Apply ordering
            if order_by:
                desc = order_by.startswith("-")
                column = order_by.lstrip("-")
                query = query.order(column, desc=desc)
            
            # Apply pagination
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)
            
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Select failed on {table}: {e}")
            raise
    
    async def select_one(
        self,
        table: str,
        columns: str = "*",
        filters: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Select a single row from a table.
        """
        results = await self.select(table, columns, filters, limit=1)
        return results[0] if results else None
    
    async def update(
        self,
        table: str,
        data: Dict[str, Any],
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Update rows in a table matching filters.
        """
        try:
            query = self.client.table(table).update(data)
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Update failed on {table}: {e}")
            raise
    
    async def delete(self, table: str, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Delete rows from a table matching filters.
        """
        try:
            query = self.client.table(table).delete()
            
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Delete failed on {table}: {e}")
            raise
    
    async def rpc(self, function_name: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """
        Call a PostgreSQL function via RPC.
        """
        try:
            response = self.client.rpc(function_name, params or {}).execute()
            return response.data if response.data else None
        except Exception as e:
            logger.error(f"RPC call to {function_name} failed: {e}")
            raise
    
    async def execute_sql(self, query: str) -> Any:
        """
        Execute raw SQL query (use sparingly, prefer typed methods).
        Note: This requires Supabase to expose SQL execution or use pg library.
        For this project, we'll primarily use the methods above.
        """
        # Not directly supported by supabase-py, would need direct pg connection
        raise NotImplementedError("Raw SQL execution not implemented. Use typed methods.")


# Global Supabase client instance
supabase_client = SupabaseClient()
