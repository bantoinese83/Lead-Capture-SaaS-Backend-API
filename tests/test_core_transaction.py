"""Tests for transaction utilities."""

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Field, Session, SQLModel

from app.core.exceptions import ConflictError
from app.core.transaction import safe_db_operation


class TransactionTestModel(SQLModel, table=True):
    """Test model for transaction tests."""

    __tablename__ = "transaction_test_model"
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)
    value: int


class TestSafeDbOperation:
    """Test safe database operations."""

    def test_successful_operation(self, db_session: Session):
        """Test successful database operation."""
        SQLModel.metadata.create_all(db_session.bind)

        with safe_db_operation(db_session):
            test_obj = TransactionTestModel(name="test", value=1)
            db_session.add(test_obj)

        # Verify commit happened
        retrieved = db_session.get(TransactionTestModel, test_obj.id)
        assert retrieved is not None

    def test_unique_constraint_violation(self, db_session: Session):
        """Test unique constraint violation handling."""
        SQLModel.metadata.create_all(db_session.bind)

        # Create first object
        test_obj1 = TransactionTestModel(name="unique", value=1)
        db_session.add(test_obj1)
        db_session.commit()

        # Try to create duplicate
        with pytest.raises(ConflictError):
            with safe_db_operation(db_session):
                test_obj2 = TransactionTestModel(name="unique", value=2)
                db_session.add(test_obj2)

        # Verify rollback happened
        db_session.rollback()
        from sqlmodel import select

        stmt = select(TransactionTestModel).where(TransactionTestModel.name == "unique")
        count = len(list(db_session.exec(stmt)))
        assert count == 1

    def test_foreign_key_violation(self, db_session: Session):
        """Test foreign key violation handling."""
        # This would require a foreign key relationship
        # For now, test that IntegrityError is caught
        SQLModel.metadata.create_all(db_session.bind)

        # Simulate foreign key error
        with pytest.raises(HTTPException) as exc:
            with safe_db_operation(db_session):
                # Create an object that would violate foreign key
                # This is a simplified test
                raise IntegrityError("foreign key", None, None)

        assert exc.value.status_code == 400

    def test_not_null_violation(self, db_session: Session):
        """Test not null constraint violation handling."""
        SQLModel.metadata.create_all(db_session.bind)

        with pytest.raises(HTTPException) as exc:
            with safe_db_operation(db_session):
                # Try to create object without required field
                test_obj = TransactionTestModel(value=1)  # Missing name
                db_session.add(test_obj)

        assert exc.value.status_code == 400

    def test_generic_sqlalchemy_error(self, db_session: Session):
        """Test generic SQLAlchemy error handling."""
        from sqlalchemy.exc import SQLAlchemyError

        SQLModel.metadata.create_all(db_session.bind)

        with pytest.raises(HTTPException) as exc:
            with safe_db_operation(db_session):
                raise SQLAlchemyError("Database error", None, None)

        assert exc.value.status_code == 500

    def test_rollback_on_error(self, db_session: Session):
        """Test that rollback happens on error."""
        SQLModel.metadata.create_all(db_session.bind)

        try:
            with safe_db_operation(db_session):
                test_obj = TransactionTestModel(name="rollback_test", value=1)
                db_session.add(test_obj)
                raise ValueError("Test error")
        except ValueError:
            pass

        # Verify rollback happened
        retrieved = db_session.get(TransactionTestModel, test_obj.id)
        assert retrieved is None
