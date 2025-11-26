"""
User management router for admin operations.
Handles user CRUD, role changes, and status updates.
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from datetime import datetime
from typing import Optional
import logging

from supabase_client import supabase_client
from schemas import (
    UserCreateRequest,
    UserUpdateRoleRequest,
    UserUpdateStatusRequest,
    UserResponse,
    UserDetailResponse,
    UserListResponse,
    MemberProfileResponse,
    UserProfileUpdateRequest,
    GenrePreferenceResponse,
    GenrePreferenceUpdateRequest
)
from dependencies import require_admin, require_librarian_or_admin, get_current_active_user
from config import settings

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=UserListResponse)
async def list_users(
    role: Optional[str] = Query(None, description="Filter by role"),
    status: Optional[str] = Query(None, description="Filter by status"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=settings.max_page_size),
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    List all users with optional filtering and pagination.
    Requires librarian or admin role.
    """
    try:
        # Build query
        query = supabase_client.client.table("users").select("*", count="exact")
        
        # Apply filters
        if role:
            query = query.eq("role", role)
        if status:
            query = query.eq("status", status)
        if search:
            query = query.or_(f"full_name.ilike.%{search}%,email.ilike.%{search}%")
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.range(offset, offset + page_size - 1).order("created_at", desc=True)
        
        response = query.execute()
        
        users = [UserResponse(**user) for user in response.data] if response.data else []
        total = response.count if hasattr(response, 'count') else len(users)
        
        return UserListResponse(
            users=users,
            total=total,
            page=page,
            page_size=page_size
        )
    
    except Exception as e:
        logger.error(f"Error listing users: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list users: {str(e)}"
        )


@router.get("/me", response_model=UserDetailResponse)
async def get_current_user_profile(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Get current user's profile information.
    """
    try:
        # Get member profile if applicable
        profile = None
        if current_user["role"] == "member":
            profile_data = await supabase_client.select_one(
                "member_profiles",
                filters={"user_id": current_user["id"]}
            )
            if profile_data:
                profile = MemberProfileResponse(**profile_data)
        
        return UserDetailResponse(
            **current_user,
            profile=profile
        )
    
    except Exception as e:
        logger.error(f"Error getting current user profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get profile: {str(e)}"
        )


@router.put("/me", response_model=UserDetailResponse)
async def update_current_user_profile(
    update_data: UserProfileUpdateRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Update current user's profile information.
    """
    try:
        # Prepare update data for users table
        user_updates = {}
        if update_data.full_name is not None:
            user_updates["full_name"] = update_data.full_name
        
        # Update users table if there are changes
        if user_updates:
            user_updates["updated_at"] = datetime.utcnow().isoformat()
            await supabase_client.update(
                "users",
                user_updates,
                {"id": current_user["id"]}
            )
            # Update current_user dict with new values
            current_user.update(user_updates)
        
        # Handle member profile fields
        if current_user["role"] == "member":
            profile_updates = {}
            if update_data.phone is not None:
                profile_updates["phone"] = update_data.phone
            if update_data.address is not None:
                profile_updates["address"] = update_data.address
            if update_data.date_of_birth is not None:
                profile_updates["date_of_birth"] = update_data.date_of_birth.isoformat()
            if update_data.profile_picture_url is not None:
                profile_updates["profile_picture_url"] = update_data.profile_picture_url
            
            # Update or create member profile if there are changes
            if profile_updates:
                profile_updates["updated_at"] = datetime.utcnow().isoformat()
                
                # Check if profile exists
                existing_profile = await supabase_client.select_one(
                    "member_profiles",
                    filters={"user_id": current_user["id"]}
                )
                
                if existing_profile:
                    await supabase_client.update(
                        "member_profiles",
                        profile_updates,
                        {"user_id": current_user["id"]}
                    )
                else:
                    profile_updates["user_id"] = current_user["id"]
                    await supabase_client.insert("member_profiles", profile_updates)
        
        # Get updated user data
        updated_user = await supabase_client.select_one("users", filters={"id": current_user["id"]})
        
        # Get member profile if applicable
        profile = None
        if updated_user["role"] == "member":
            profile_data = await supabase_client.select_one(
                "member_profiles",
                filters={"user_id": updated_user["id"]}
            )
            if profile_data:
                profile = MemberProfileResponse(**profile_data)
        
        logger.info(f"User profile updated: {updated_user['email']}")
        
        return UserDetailResponse(
            **updated_user,
            profile=profile
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update profile: {str(e)}"
        )


@router.get("/{user_id}", response_model=UserDetailResponse)
async def get_user(
    user_id: int,
    current_user: dict = Depends(require_librarian_or_admin)
):
    """
    Get detailed user information by ID.
    Requires librarian or admin role.
    """
    try:
        user = await supabase_client.select_one("users", filters={"id": user_id})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Get member profile if applicable
        profile = None
        if user["role"] == "member":
            profile_data = await supabase_client.select_one(
                "member_profiles",
                filters={"user_id": user_id}
            )
            if profile_data:
                profile = MemberProfileResponse(**profile_data)
        
        return UserDetailResponse(**user, profile=profile)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user: {str(e)}"
        )


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: UserCreateRequest,
    current_user: dict = Depends(require_admin)
):
    """
    Create a new user (admin, librarian, or member).
    Only admins can create users via this endpoint.
    """
    try:
        # Check if email already exists
        existing_user = await supabase_client.select_one(
            "users",
            filters={"email": request.email}
        )
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create Supabase Auth user
        auth_user = await supabase_client.create_auth_user(
            email=request.email,
            password=request.password
        )
        
        if not auth_user or not auth_user.get("id"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create authentication account"
            )
        
        # Create user in database
        user_data = {
            "auth_user_id": auth_user["id"],
            "email": request.email,
            "full_name": request.full_name,
            "role": request.role.value,
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        db_user = await supabase_client.insert("users", user_data)
        
        # Create member profile if role is member
        if request.role.value == "member":
            profile_data = {
                "user_id": db_user["id"],
                "membership_date": datetime.utcnow().date().isoformat(),
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }
            await supabase_client.insert("member_profiles", profile_data)
        
        logger.info(f"User created by admin: {request.email} (role: {request.role.value})")
        
        return UserResponse(**db_user)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create user: {str(e)}"
        )


@router.patch("/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    user_id: int,
    request: UserUpdateRoleRequest,
    current_user: dict = Depends(require_admin)
):
    """
    Update a user's role.
    Only admins can change user roles.
    """
    try:
        user = await supabase_client.select_one("users", filters={"id": user_id})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent changing own role
        if user_id == current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change your own role"
            )
        
        # Update role
        updated_users = await supabase_client.update(
            "users",
            {
                "role": request.role.value,
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": user_id}
        )
        
        if not updated_users:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user role"
            )
        
        # Create member profile if changing to member and doesn't exist
        if request.role.value == "member":
            existing_profile = await supabase_client.select_one(
                "member_profiles",
                filters={"user_id": user_id}
            )
            if not existing_profile:
                profile_data = {
                    "user_id": user_id,
                    "membership_date": datetime.utcnow().date().isoformat(),
                    "created_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat()
                }
                await supabase_client.insert("member_profiles", profile_data)
        
        logger.info(f"User role updated: {user['email']} -> {request.role.value}")
        
        return UserResponse(**updated_users[0])
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user role: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user role: {str(e)}"
        )


@router.patch("/{user_id}/status", response_model=UserResponse)
async def update_user_status(
    user_id: int,
    request: UserUpdateStatusRequest,
    current_user: dict = Depends(require_admin)
):
    """
    Activate or deactivate a user account.
    Only admins can change user status.
    """
    try:
        user = await supabase_client.select_one("users", filters={"id": user_id})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent deactivating own account
        if user_id == current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot change your own account status"
            )
        
        # Update status
        updated_users = await supabase_client.update(
            "users",
            {
                "status": request.status.value,
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": user_id}
        )
        
        if not updated_users:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user status"
            )
        
        logger.info(f"User status updated: {user['email']} -> {request.status.value}")
        
        return UserResponse(**updated_users[0])
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update user status: {str(e)}"
        )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    current_user: dict = Depends(require_admin)
):
    """
    Delete a user account (soft delete by setting status to inactive).
    Only admins can delete users.
    """
    try:
        user = await supabase_client.select_one("users", filters={"id": user_id})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Prevent deleting own account
        if user_id == current_user["id"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete your own account"
            )
        
        # Soft delete by setting status to inactive
        await supabase_client.update(
            "users",
            {
                "status": "inactive",
                "updated_at": datetime.utcnow().isoformat()
            },
            {"id": user_id}
        )
        
        logger.info(f"User deleted (soft): {user['email']}")
        
        return None
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete user: {str(e)}"
        )


@router.get("/me/genre-preferences", response_model=list[GenrePreferenceResponse])
async def get_user_genre_preferences(
    current_user: dict = Depends(get_current_active_user)
):
    """
    Get current user's genre preferences.
    """
    try:
        # Query genre preferences with genre names
        response = supabase_client.client.table("user_genre_preferences")\
            .select("genre_id, preference_score, genres(name)")\
            .eq("user_id", current_user["id"])\
            .execute()
        
        preferences = []
        if response.data:
            for pref in response.data:
                preferences.append(GenrePreferenceResponse(
                    genre_id=pref["genre_id"],
                    genre_name=pref["genres"]["name"],
                    preference_score=pref["preference_score"]
                ))
        
        return preferences
    
    except Exception as e:
        logger.error(f"Error getting genre preferences: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get genre preferences: {str(e)}"
        )


@router.put("/me/genre-preferences", response_model=list[GenrePreferenceResponse])
async def update_user_genre_preferences(
    preferences: list[GenrePreferenceUpdateRequest],
    current_user: dict = Depends(get_current_active_user)
):
    """
    Update current user's genre preferences. Replaces all existing preferences.
    """
    try:
        # Delete existing preferences
        supabase_client.client.table("user_genre_preferences")\
            .delete()\
            .eq("user_id", current_user["id"])\
            .execute()
        
        # Insert new preferences
        if preferences:
            new_prefs = [
                {
                    "user_id": current_user["id"],
                    "genre_id": pref.genre_id,
                    "preference_score": pref.preference_score
                }
                for pref in preferences
            ]
            supabase_client.client.table("user_genre_preferences")\
                .insert(new_prefs)\
                .execute()
        
        # Get updated preferences with genre names
        response = supabase_client.client.table("user_genre_preferences")\
            .select("genre_id, preference_score, genres(name)")\
            .eq("user_id", current_user["id"])\
            .execute()
        
        result = []
        if response.data:
            for pref in response.data:
                result.append(GenrePreferenceResponse(
                    genre_id=pref["genre_id"],
                    genre_name=pref["genres"]["name"],
                    preference_score=pref["preference_score"]
                ))
        
        logger.info(f"Genre preferences updated for user: {current_user['email']}")
        
        return result
    
    except Exception as e:
        logger.error(f"Error updating genre preferences: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update genre preferences: {str(e)}"
        )

