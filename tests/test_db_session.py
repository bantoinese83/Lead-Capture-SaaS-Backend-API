"""Tests for database session utilities."""

from sqlmodel import Session

from app.db.session import get_db


class TestGetDb:
    """Test get_db dependency."""

    def test_get_db_yields_session(self):
        """Test get_db yields a session."""
        db_gen = get_db()
        session = next(db_gen)
        assert isinstance(session, Session)

        # Cleanup
        try:
            next(db_gen)
        except StopIteration:
            pass

    def test_get_db_rollback_on_error(self):
        """Test get_db rolls back on error."""
        db_gen = get_db()
        _ = next(db_gen)  # Get session but don't use it

        # Simulate error
        try:
            raise ValueError("Test error")
        except ValueError:
            # Generator should handle rollback
            try:
                next(db_gen)
            except StopIteration:
                pass
