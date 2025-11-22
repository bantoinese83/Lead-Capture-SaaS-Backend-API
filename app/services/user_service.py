from datetime import datetime, timedelta

from sqlmodel import Session, select

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import generate_password_reset_token, get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    """Service for user management operations."""

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User | None:
        """Get user by ID - optimized for primary key lookup."""
        return db.get(User, user_id)

    @staticmethod
    def get_by_email(db: Session, email: str) -> User | None:
        """Get user by email - uses indexed column."""
        stmt = select(User).where(User.email == email)
        return db.exec(stmt).first()

    @staticmethod
    def create(db: Session, user_in: UserCreate) -> User:
        """Create a new user with edge case handling."""
        # Check for duplicate email (case-insensitive)
        existing_user = UserService.get_by_email(db, user_in.email)
        if existing_user:
            raise ConflictError("Email already registered")

        # Validate email is not empty after processing
        if not user_in.email or not user_in.email.strip():
            raise ValueError("Email cannot be empty")

        # Validate password is not empty
        if not user_in.password:
            raise ValueError("Password cannot be empty")

        try:
            user = User(
                email=user_in.email.strip().lower(),
                hashed_password=get_password_hash(user_in.password),
                full_name=user_in.full_name.strip() if user_in.full_name else None,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except Exception as e:
            db.rollback()
            # Check if it's a duplicate email error
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                raise ConflictError("Email already registered") from e
            raise

    @staticmethod
    def update(db: Session, user_id: int, user_in: UserUpdate) -> User:
        """Update user information."""
        user = UserService.get_by_id(db, user_id)
        if not user:
            raise NotFoundError("User")

        update_data = user_in.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

        # Use setattr for dynamic updates
        for field, value in update_data.items():
            setattr(user, field, value)

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate(db: Session, email: str, password: str) -> User | None:
        """Authenticate a user by email and password with edge case handling."""
        # Validate inputs
        if not email or not email.strip():
            return None
        if not password:
            return None

        # Normalize email
        email = email.strip().lower()

        try:
            user = UserService.get_by_email(db, email)
            if not user:
                return None

            # Check if user is active
            if not user.is_active:
                return None

            # Verify password (use constant-time comparison)
            if not verify_password(password, user.hashed_password):
                return None

            return user
        except Exception:
            # Fail securely - don't reveal if user exists
            return None

    @staticmethod
    def request_password_reset(db: Session, email: str) -> bool:
        """Request password reset - generates token and sets expiration."""
        user = UserService.get_by_email(db, email.strip().lower())
        if not user:
            # Don't reveal if user exists - return True anyway
            return True

        # Generate reset token
        reset_token = generate_password_reset_token()
        user.password_reset_token = reset_token
        user.password_reset_expires = datetime.utcnow() + timedelta(hours=1)  # 1 hour expiry
        db.commit()

        # TODO: Send email with reset link
        # In production, integrate with email service (SendGrid, AWS SES, etc.)
        # For now, the token is stored and can be retrieved via API

        return True

    @staticmethod
    def reset_password(db: Session, token: str, new_password: str) -> User:
        """Reset password using reset token."""
        if not token or not token.strip():
            raise ValueError("Reset token is required")

        if not new_password:
            raise ValueError("New password is required")

        # Find user by reset token
        now = datetime.utcnow()
        stmt = select(User).where(
            User.password_reset_token == token.strip(),
            User.password_reset_expires.isnot(None),  # type: ignore[attr-defined]
            User.password_reset_expires > now,  # type: ignore[operator]
        )
        user = db.exec(stmt).first()

        if not user:
            raise NotFoundError("Invalid or expired reset token")

        # Update password and clear reset token
        user.hashed_password = get_password_hash(new_password)
        user.password_reset_token = None
        user.password_reset_expires = None
        db.commit()
        db.refresh(user)

        return user
