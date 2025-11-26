"""
Authentication and authorization dependencies.
Handles JWT validation and role-based access control.
"""
from fastapi import Depends, HTTPException, status, Header
from typing import Optional, List
from functools import wraps
import logging

from supabase_client import supabase_client
from config import settings

logger = logging.getLogger(__name__)


async def get_current_user_from_token(authorization: Optional[str] = Header(None)) -> dict:
    """
    Dependency to extract and validate user from JWT token.
    Returns the user dict from our users table.
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract token from "Bearer <token>"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError("Invalid authentication scheme")
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify token with Supabase
    auth_user = await supabase_client.verify_token(token)
    if not auth_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from our database by auth_user_id
    user = await supabase_client.select_one(
        "users",
        filters={"auth_user_id": auth_user["id"]}
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in database"
        )
    
    if user["status"] != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    return user


async def get_current_active_user(
    current_user: dict = Depends(get_current_user_from_token)
) -> dict:
    """
    Dependency that ensures user is active.
    """
    return current_user


def require_role(allowed_roles: List[str]):
    """
    Dependency factory to check if user has one of the allowed roles.
    Usage: depend_on=Depends(require_role(["admin", "librarian"]))
    """
    async def role_checker(current_user: dict = Depends(get_current_active_user)) -> dict:
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user
    
    return role_checker


# Convenience dependencies for common role checks
async def require_admin(current_user: dict = Depends(get_current_active_user)) -> dict:
    """Dependency that requires admin role."""
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


async def require_librarian_or_admin(current_user: dict = Depends(get_current_active_user)) -> dict:
    """Dependency that requires librarian or admin role."""
    if current_user["role"] not in ["admin", "librarian"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Librarian or admin access required"
        )
    return current_user


async def require_member(current_user: dict = Depends(get_current_active_user)) -> dict:
    """Dependency that ensures user is a member (any authenticated user)."""
    return current_user
