from datetime import date
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.services.lead_service import LeadService

router = APIRouter()


@router.get(
    "/statistics",
    summary="Get lead statistics",
    description="Get aggregated statistics for leads including counts by status, total leads, and date range filtering.",
    response_description="Lead statistics",
    tags=["dashboard"],
    operation_id="get_statistics",
    responses={
        200: {
            "description": "Statistics retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "total_leads": 150,
                        "by_status": {
                            "new": 50,
                            "contacted": 30,
                            "qualified": 40,
                            "converted": 20,
                            "lost": 10,
                        },
                        "by_client": {"1": 25, "2": 30},
                        "start_date": "2024-01-01",
                        "end_date": "2024-01-31",
                    }
                }
            },
        },
    },
)
def get_statistics(
    start_date: date | None = Query(None, description="Start date for statistics (YYYY-MM-DD)"),
    end_date: date | None = Query(None, description="End date for statistics (YYYY-MM-DD)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """
    Get aggregated statistics for leads.

    - **start_date**: Optional start date for filtering (YYYY-MM-DD)
    - **end_date**: Optional end date for filtering (YYYY-MM-DD)

    Returns statistics including:
    - Total leads count
    - Leads grouped by status
    - Leads grouped by client
    - Date range applied (if provided)
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )

    # Validate date range
    if start_date and end_date and end_date < start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be after or equal to start date",
        )

    try:
        return LeadService.get_statistics(
            db,
            current_user.id,
            start_date=start_date,
            end_date=end_date,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
