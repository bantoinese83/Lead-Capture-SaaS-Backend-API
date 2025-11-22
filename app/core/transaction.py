"""Database transaction utilities for handling edge cases."""

from collections.abc import Generator
from contextlib import contextmanager

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlmodel import Session

from app.core.exceptions import ConflictError


@contextmanager
def safe_db_operation(db: Session) -> Generator[None, None, None]:
    """Context manager for safe database operations with proper error handling."""
    try:
        yield
        db.commit()
    except IntegrityError as e:
        db.rollback()
        # Check for specific constraint violations
        error_msg = str(e.orig) if hasattr(e, "orig") else str(e)

        if "unique" in error_msg.lower() or "duplicate" in error_msg.lower():
            raise ConflictError("A record with this value already exists") from e
        elif "foreign key" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Referenced record does not exist",
            ) from e
        elif "not null" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Required field is missing",
            ) from e
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Database constraint violation",
            ) from e
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database operation failed",
        ) from e
    except Exception:
        db.rollback()
        raise
