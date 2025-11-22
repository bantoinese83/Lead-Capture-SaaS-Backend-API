from collections.abc import Generator

from sqlalchemy.pool import QueuePool
from sqlmodel import Session, create_engine

from app.core.config import settings

# Optimized engine configuration for performance
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Verify connections before using
    poolclass=QueuePool,  # Use connection pooling
    pool_size=10,  # Number of connections to maintain
    max_overflow=20,  # Additional connections when pool is exhausted
    pool_recycle=3600,  # Recycle connections after 1 hour
    echo=False,  # Set to True for SQL debugging
    connect_args={
        "connect_timeout": 10,  # Connection timeout
        "application_name": "lead_capture_api",  # Identify in pg_stat_activity
    },
)


def get_db() -> Generator[Session, None, None]:
    """Dependency for getting database session with automatic cleanup."""
    with Session(engine) as session:
        try:
            yield session
        except Exception:
            session.rollback()  # Rollback on error
            raise
        finally:
            # Session context manager handles close automatically
            pass
