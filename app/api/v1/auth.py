from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.db.session import get_db
from app.models.user import User as UserModel
from app.schemas.user import (
    ForgotPasswordRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    Token,
    User,
    UserCreate,
)
from app.services.user_service import UserService

router = APIRouter()


@router.post(
    "/signup",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account with email and password. Returns the created user object.",
    response_description="The newly created user",
    tags=["authentication"],
    operation_id="signup",
    responses={
        201: {
            "description": "User successfully created",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "email": "user@example.com",
                        "full_name": "John Doe",
                        "is_active": True,
                        "is_superuser": False,
                        "created_at": "2024-01-01T00:00:00",
                    }
                }
            },
        },
        400: {"description": "Invalid input data"},
        409: {"description": "Email already exists"},
    },
)
def signup(user_in: UserCreate, db: Session = Depends(get_db)) -> User:
    """
    Register a new user account.

    - **email**: Valid email address (must be unique)
    - **password**: Password (min 8 characters, must contain uppercase, lowercase, digit, and special character)
    - **full_name**: Optional full name

    Returns the created user object without the password.
    """
    user = UserService.create(db, user_in)
    return user


@router.post(
    "/login",
    response_model=Token,
    summary="Authenticate user",
    description="Login with email and password to receive JWT access and refresh tokens.",
    response_description="JWT tokens for authentication",
    tags=["authentication"],
    operation_id="login",
    responses={
        200: {
            "description": "Successfully authenticated",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                        "token_type": "bearer",
                    }
                }
            },
        },
        401: {"description": "Invalid credentials"},
    },
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    """
    Authenticate user and return JWT tokens.

    - **username**: User email address
    - **password**: User password

    Returns access token (30 min expiry) and refresh token (7 days expiry).
    Use the access token in the Authorization header for protected endpoints.
    """
    # Validate inputs
    if not form_data.username or not form_data.username.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is required",
        )

    if not form_data.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is required",
        )

    # Authenticate user
    user = UserService.authenticate(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Validate user has an ID
    if user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User ID is missing",
        )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.id}, expires_delta=access_token_expires)
    refresh_token = create_refresh_token(data={"sub": user.id})

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post(
    "/refresh",
    response_model=Token,
    summary="Refresh access token",
    description="Generate a new access token using a valid refresh token.",
    response_description="New JWT tokens",
    tags=["authentication"],
    operation_id="refresh_token",
    responses={
        200: {
            "description": "Tokens refreshed successfully",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                        "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                        "token_type": "bearer",
                    }
                }
            },
        },
        401: {"description": "Invalid or expired refresh token"},
    },
)
def refresh_token(
    token_request: RefreshTokenRequest,
    db: Session = Depends(get_db),
) -> Token:
    """
    Refresh access token using refresh token.

    - **refresh_token**: Valid refresh token (7 days expiry)

    Returns a new access token and refresh token pair.
    """
    # Validate refresh token is provided
    if not token_request.refresh_token or not token_request.refresh_token.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token is required",
        )

    payload = decode_token(token_request.refresh_token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    user_id: int | None = payload.get("sub")
    if user_id is None or not isinstance(user_id, int) or user_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    user = UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive",
        )

    if user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User ID is missing",
        )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.id}, expires_delta=access_token_expires)
    new_refresh_token = create_refresh_token(data={"sub": user.id})

    return Token(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )


@router.get(
    "/me",
    response_model=User,
    summary="Get current user",
    description="Get information about the currently authenticated user.",
    response_description="Current user information",
    tags=["authentication"],
    operation_id="get_current_user",
    responses={
        200: {
            "description": "User information",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "email": "user@example.com",
                        "full_name": "John Doe",
                        "is_active": True,
                        "is_superuser": False,
                        "created_at": "2024-01-01T00:00:00",
                    }
                }
            },
        },
        401: {"description": "Not authenticated"},
    },
)
def get_current_user_info(current_user: UserModel = Depends(get_current_user)) -> User:
    """
    Get current authenticated user information.

    Requires valid JWT access token in Authorization header.
    Returns the user object for the authenticated user.
    """
    return current_user


@router.post(
    "/forgot-password",
    status_code=status.HTTP_200_OK,
    summary="Request password reset",
    description="Request a password reset token. A reset token will be generated and sent via email (if email service is configured).",
    response_description="Success message",
    tags=["authentication"],
    operation_id="forgot_password",
    responses={
        200: {
            "description": "Password reset request processed",
            "content": {
                "application/json": {
                    "example": {
                        "message": "If an account with that email exists, a password reset link has been sent."
                    }
                }
            },
        },
    },
)
def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """
    Request password reset.

    - **email**: User email address

    Always returns success to prevent email enumeration attacks.
    If the email exists, a reset token is generated (valid for 1 hour).
    """
    # Always return success to prevent email enumeration
    UserService.request_password_reset(db, request.email)
    return {"message": "If an account with that email exists, a password reset link has been sent."}


@router.post(
    "/reset-password",
    status_code=status.HTTP_200_OK,
    summary="Reset password",
    description="Reset user password using a valid reset token.",
    response_description="Success message",
    tags=["authentication"],
    operation_id="reset_password",
    responses={
        200: {
            "description": "Password reset successfully",
            "content": {
                "application/json": {"example": {"message": "Password has been reset successfully"}}
            },
        },
        400: {"description": "Invalid token or password requirements not met"},
    },
)
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """
    Reset password using reset token.

    - **token**: Password reset token (from forgot-password endpoint)
    - **new_password**: New password (min 8 characters, must contain uppercase, lowercase, digit, and special character)

    Token must be valid and not expired (1 hour expiry).
    """
    try:
        UserService.reset_password(db, request.token, request.new_password)
        return {"message": "Password has been reset successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
