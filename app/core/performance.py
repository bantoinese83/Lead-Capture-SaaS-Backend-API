"""Performance optimization utilities."""

from typing import Any, TypeVar

from sqlalchemy import exists, select
from sqlmodel import Session, SQLModel

T = TypeVar("T", bound=SQLModel)


def exists_check(db: Session, model: type[T], **filters: Any) -> bool:
    """Efficiently check if a record exists without loading it into memory."""
    conditions = [getattr(model, key) == value for key, value in filters.items()]
    stmt = select(exists().where(*conditions))  # type: ignore[arg-type, call-overload]
    result = db.exec(stmt)  # type: ignore[call-overload]
    return bool(result.one())


def bulk_get_by_ids(db: Session, model: type[T], ids: list[int]) -> list[T]:
    """Efficiently fetch multiple records by IDs in a single query."""
    # SQLModel models have id attribute, but type checker doesn't know this
    return db.query(model).filter(model.id.in_(ids)).all()  # type: ignore[attr-defined]
