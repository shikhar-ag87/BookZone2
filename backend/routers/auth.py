"""
Authentication router for user registration and login.
Integrates with Supabase Auth and manages user records in our database.
"""
from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime
import logging

from supabase_client import supabase_client
from schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    AuthTokenResponse,
    UserResponse,
    UserDetailResponse,
    UserProfileUpdateRequest,
    MemberProfileResponse
)
from dependencies import get_current_active_user

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
async def register(request: UserRegisterRequest):
    """
    Public registration endpoint - creates both Supabase Auth user and database record.
    No approval needed - immediately creates active member account.
    """
    try:
        # Check if email already exists in our database
        existing_user = await supabase_client.select_one(
            "users",
            filters={"email": request.email}
        )
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create user in Supabase Auth
        auth_user = await supabase_client.create_auth_user(
            email=request.email,
            password=request.password
        )
        
        if not auth_user or not auth_user.get("id"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create authentication account"
            )
        
        # Create user record in our database
        user_data = {
            "auth_user_id": auth_user["id"],
            "email": request.email,
            "full_name": request.full_name,
            "role": "member",
            "status": "active",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        db_user = await supabase_client.insert("users", user_data)
        
        # Create member profile
        profile_data = {
            "user_id": db_user["id"],
            "membership_date": datetime.utcnow().date().isoformat(),
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        await supabase_client.insert("member_profiles", profile_data)
        
        # Sign in to get tokens
        auth_response = await supabase_client.sign_in_with_password(
            email=request.email,
            password=request.password
        )
        
        logger.info(f"New user registered: {request.email}")
        
        return AuthTokenResponse(
            access_token=auth_response["access_token"],
            refresh_token=auth_response.get("refresh_token"),
            user=UserResponse(
                id=db_user["id"],
                email=db_user["email"],
                full_name=db_user["full_name"],
                role=db_user["role"],
                status=db_user["status"],
                created_at=db_user["created_at"]
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=AuthTokenResponse)
async def login(request: UserLoginRequest):
    """
    Login endpoint - authenticates via Supabase and returns JWT token.
    """
    try:
        # Authenticate with Supabase
        auth_response = await supabase_client.sign_in_with_password(
            email=request.email,
            password=request.password
        )
        
        if not auth_response.get("user"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Get user from our database
        db_user = await supabase_client.select_one(
            "users",
            filters={"auth_user_id": auth_response["user"]["id"]}
        )
        
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User account not found"
            )
        
        if db_user["status"] != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is inactive. Please contact administrator."
            )
        
        logger.info(f"User logged in: {request.email}")
        
        return AuthTokenResponse(
            access_token=auth_response["access_token"],
            refresh_token=auth_response.get("refresh_token"),
            user=UserResponse(
                id=db_user["id"],
                email=db_user["email"],
                full_name=db_user["full_name"],
                role=db_user["role"],
                status=db_user["status"],
                created_at=db_user["created_at"]
            )
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_active_user)):
    """
    Logout endpoint (optional - frontend can just discard token).
    """
    logger.info(f"User logged out: {current_user['email']}")
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserDetailResponse)
async def get_current_user_profile(current_user: dict = Depends(get_current_active_user)):
    """
    Get current user's profile with member profile if applicable.
    """
    # Get member profile if user is a member
    profile = None
    if current_user["role"] == "member":
        profile_data = await supabase_client.select_one(
            "member_profiles",
            filters={"user_id": current_user["id"]}
        )
        if profile_data:
            profile = MemberProfileResponse(**profile_data)
    
    return UserDetailResponse(
        id=current_user["id"],
        email=current_user["email"],
        full_name=current_user["full_name"],
        role=current_user["role"],
        status=current_user["status"],
        created_at=current_user["created_at"],
        updated_at=current_user["updated_at"],
        profile=profile
    )


@router.patch("/me", response_model=UserDetailResponse)
async def update_current_user_profile(
    request: UserProfileUpdateRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """
    Update current user's profile information.
    """
    try:
        # Update user table if name changed
        if request.full_name:
            await supabase_client.update(
                "users",
                {"full_name": request.full_name, "updated_at": datetime.utcnow().isoformat()},
                {"id": current_user["id"]}
            )
        
        # Update member profile if user is a member
        if current_user["role"] == "member":
            profile_updates = {}
            if request.phone is not None:
                profile_updates["phone"] = request.phone
            if request.address is not None:
                profile_updates["address"] = request.address
            if request.date_of_birth is not None:
                profile_updates["date_of_birth"] = request.date_of_birth.isoformat()
            if request.profile_picture_url is not None:
                profile_updates["profile_picture_url"] = request.profile_picture_url
            
            if profile_updates:
                profile_updates["updated_at"] = datetime.utcnow().isoformat()
                await supabase_client.update(
                    "member_profiles",
                    profile_updates,
                    {"user_id": current_user["id"]}
                )
        
        # Fetch updated user data
        updated_user = await supabase_client.select_one(
            "users",
            filters={"id": current_user["id"]}
        )
        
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
    
    except Exception as e:
        logger.error(f"Profile update error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update profile: {str(e)}"
        )
