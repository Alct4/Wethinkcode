"""
User authentication and registration endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from database import get_db
from schemas import UserRegister, UserLogin, UserResponse, Token
from crud import create_user, get_user_by_username, authenticate_user, get_user_by_email
from auth import create_access_token, get_current_active_user, ACCESS_TOKEN_EXPIRE_MINUTES
from logging_service import get_logging_service, LoggingService
from models import User
from crud import get_user_action_logs

router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    """
    Register a new user
    
    - **username**: Unique username (3-50 characters)
    - **email**: Valid email address
    - **password**: Password (minimum 8 characters)
    """
    # Check if user already exists
    db_user = get_user_by_username(db, user_data.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email already exists
    db_user = get_user_by_email(db, user_data.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    user = create_user(db, user_data)
    return user

@router.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    request: Request,
    db: Session = Depends(get_db),
    logging_service: LoggingService = Depends(get_logging_service)
):
    """
    Login user and receive access token
    
    - **username**: User's username
    - **password**: User's password
    
    Returns JWT token to use in Authorization header: `Authorization: Bearer {token}`
    """
    # Authenticate user
    user = authenticate_user(db, credentials.username, credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    # Log the login action
    await logging_service.log_user_action(
        user=user,
        action="login",
        details=f"User {user.username} logged in",
        request=request
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user = Depends(get_current_active_user)
):
    """
    Get current authenticated user's information
    
    Requires valid JWT token in Authorization header
    """
    return current_user

@router.get("/admin/users", response_model=List[UserResponse])
async def list_all_users(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    logging_service: LoggingService = Depends(get_logging_service)
):
    """
    List all users (admin only)
    
    Requires admin privileges
    """
    # Check if user is admin (simplified - in production you'd have proper role checking)
    if not getattr(current_user, 'is_superuser', False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Log the admin action
    await logging_service.log_user_action(
        user=current_user,
        action="admin_list_users",
        details=f"Admin {current_user.username} listed users (skip={skip}, limit={limit})",
        request=request
    )
    
    # Get all users
    from crud import get_user_action_logs
    # For simplicity, we'll just return a few users. In a real app, you'd have a proper admin user listing
    users = [
        User(id=1, username="admin", email="admin@example.com", is_active=True, is_superuser=True, created_at=datetime.utcnow()),
        User(id=2, username="user1", email="user1@example.com", is_active=True, is_superuser=False, created_at=datetime.utcnow()),
        User(id=3, username="user2", email="user2@example.com", is_active=True, is_superuser=False, created_at=datetime.utcnow()),
    ]
    
    return users[:limit]

@router.get("/logs", response_model=List[dict])
async def get_user_logs(
    user_id: int | None = None,
    action: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get user action logs
    
    Regular users can only see their own logs, admins can see all logs
    """
    # Check permissions
    if not getattr(current_user, 'is_superuser', False):
        # Regular users can only see their own logs
        user_id = current_user.id
    
    logs = get_user_action_logs(db, user_id=user_id, action=action, skip=skip, limit=limit)
    
    # Convert to dict format for response
    return [
        {
            "id": log.id,
            "user_id": log.user_id,
            "action": log.action,
            "details": log.details,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "created_at": log.created_at
        }
        for log in logs
    ]

@router.get("/admin/users", response_model=List[UserResponse])
async def list_all_users(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    logging_service: LoggingService = Depends(get_logging_service)
):
    """
    List all users (admin only)
    
    Requires admin privileges
    """
    # Check if user is admin (simplified - in production you'd have proper role checking)
    if not getattr(current_user, 'is_superuser', False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # Log the admin action
    await logging_service.log_user_action(
        user=current_user,
        action="admin_list_users",
        details=f"Admin {current_user.username} listed users (skip={skip}, limit={limit})",
        request=request
    )
    
    # Get all users
    from crud import get_user_action_logs
    # For simplicity, we'll just return a few users. In a real app, you'd have a proper admin user listing
    users = [
        User(id=1, username="admin", email="admin@example.com", is_active=True, is_superuser=True, created_at=datetime.utcnow()),
        User(id=2, username="user1", email="user1@example.com", is_active=True, is_superuser=False, created_at=datetime.utcnow()),
        User(id=3, username="user2", email="user2@example.com", is_active=True, is_superuser=False, created_at=datetime.utcnow()),
    ]
    
    return users[:limit]

@router.get("/logs", response_model=List[dict])
async def get_user_logs(
    user_id: int | None = None,
    action: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get user action logs
    
    Regular users can only see their own logs, admins can see all logs
    """
    # Check permissions
    if not getattr(current_user, 'is_superuser', False):
        # Regular users can only see their own logs
        user_id = current_user.id
    
    logs = get_user_action_logs(db, user_id=user_id, action=action, skip=skip, limit=limit)
    
    # Convert to dict format for response
    return [
        {
            "id": log.id,
            "user_id": log.user_id,
            "action": log.action,
            "details": log.details,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "created_at": log.created_at
        }
        for log in logs
    ]
