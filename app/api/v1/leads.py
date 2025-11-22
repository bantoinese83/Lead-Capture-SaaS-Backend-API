from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.lead import Lead, LeadCapture, LeadCreate, LeadUpdate
from app.services.lead_service import LeadService

router = APIRouter()


@router.post(
    "",
    response_model=Lead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a lead",
    description="Create a new lead for the authenticated user. Can optionally assign to a client.",
    response_description="The created lead",
    tags=["leads"],
    operation_id="create_lead",
    responses={
        201: {"description": "Lead created successfully"},
        400: {"description": "Invalid input data"},
        404: {"description": "Client not found (if client_id provided)"},
    },
)
def create_lead(
    lead_in: LeadCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Lead:
    """
    Create a new lead.

    - **name**: Lead name (required)
    - **email**: Lead email (optional)
    - **phone**: Lead phone (optional)
    - **company**: Company name (optional)
    - **status**: Lead status (default: "new", options: new, contacted, qualified, converted, lost)
    - **source**: Lead source (optional)
    - **notes**: Additional notes (optional)
    - **client_id**: Optional client ID to assign lead to
    - **extra_data**: Optional metadata dictionary
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return LeadService.create(db, lead_in, current_user.id)


@router.get(
    "",
    response_model=list[Lead],
    summary="List leads",
    description="Get all leads for the authenticated user with optional filtering and pagination.",
    response_description="List of leads",
    tags=["leads"],
    operation_id="list_leads",
    responses={
        200: {"description": "List of leads"},
    },
)
def get_leads(
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    client_id: int | None = Query(None, gt=0, description="Filter by client ID"),
    status: str | None = Query(
        None, description="Filter by status (new, contacted, qualified, converted, lost)"
    ),
    start_date: date | None = Query(
        None, description="Filter leads created on or after this date (YYYY-MM-DD)"
    ),
    end_date: date | None = Query(
        None, description="Filter leads created on or before this date (YYYY-MM-DD)"
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Lead]:
    """
    Get all leads with optional filters.

    Supports filtering by:
    - **client_id**: Filter by specific client
    - **status**: Filter by lead status
    - **start_date** / **end_date**: Filter by creation date range

    Supports pagination with **skip** and **limit** parameters.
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

    # Validate status if provided
    if status:
        valid_statuses = ["new", "contacted", "qualified", "converted", "lost"]
        if status.strip().lower() not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}",
            )

    try:
        return LeadService.get_all(
            db,
            current_user.id,
            skip=skip,
            limit=limit,
            client_id=client_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e


@router.get(
    "/{lead_id}",
    response_model=Lead,
    summary="Get lead by ID",
    description="Get a specific lead by its ID. User must own the lead.",
    response_description="Lead details",
    tags=["leads"],
    operation_id="get_lead",
    responses={
        200: {"description": "Lead found"},
        404: {"description": "Lead not found"},
    },
)
def get_lead(
    lead_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Lead:
    """
    Get a specific lead by ID.

    - **lead_id**: Lead ID (path parameter)

    Returns the lead if it exists and belongs to the authenticated user.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    lead = LeadService.get_by_id(db, lead_id, current_user.id)
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found",
        )
    return lead


@router.patch(
    "/{lead_id}",
    response_model=Lead,
    summary="Update lead",
    description="Update a lead. Only provided fields will be updated.",
    response_description="Updated lead",
    tags=["leads"],
    operation_id="update_lead",
    responses={
        200: {"description": "Lead updated successfully"},
        404: {"description": "Lead not found"},
    },
)
def update_lead(
    lead_id: int,
    lead_in: LeadUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Lead:
    """
    Update a lead.

    - **lead_id**: Lead ID (path parameter)
    - All fields in request body are optional - only provided fields will be updated

    Returns the updated lead.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return LeadService.update(db, lead_id, lead_in, current_user.id)


@router.delete(
    "/{lead_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete lead",
    description="Soft delete a lead. The lead is marked as deleted but not removed from the database.",
    tags=["leads"],
    operation_id="delete_lead",
    responses={
        204: {"description": "Lead deleted successfully"},
        404: {"description": "Lead not found"},
    },
)
def delete_lead(
    lead_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """
    Soft delete a lead.

    - **lead_id**: Lead ID (path parameter)

    Performs a soft delete - the lead is marked as deleted but remains in the database.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    LeadService.delete(db, lead_id, current_user.id)
    return None


@router.post(
    "/capture",
    response_model=Lead,
    status_code=status.HTTP_201_CREATED,
    summary="Capture lead (public)",
    description="Public endpoint to capture a lead from a form submission. No authentication required.",
    response_description="The captured lead",
    tags=["leads"],
    operation_id="capture_lead",
    responses={
        201: {"description": "Lead captured successfully"},
        400: {"description": "Invalid input or user inactive"},
        404: {"description": "User not found"},
    },
)
def capture_lead(
    lead_in: LeadCapture,
    user_id: int = Query(..., description="User ID to assign the lead to", gt=0),
    source: str = Query("form", description="Lead source", max_length=100),
    db: Session = Depends(get_db),
) -> Lead:
    """
    Public endpoint to capture a lead from a form submission.

    - **user_id**: User ID to assign the lead to (query parameter, required)
    - **source**: Lead source (query parameter, default: "form")
    - **name**: Lead name (required in body)
    - **email**: Lead email (optional in body)
    - **phone**: Lead phone (optional in body)
    - **company**: Company name (optional in body)

    No authentication required. Used for public lead capture forms.
    """
    # Validate user_id exists
    from app.services.user_service import UserService

    user = UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is inactive",
        )

    try:
        return LeadService.capture(db, lead_in, user_id, source=source)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e


@router.post(
    "/webhook",
    response_model=Lead,
    status_code=status.HTTP_201_CREATED,
    summary="Webhook lead capture",
    description="Webhook endpoint to receive leads from external sources. No authentication required (webhook signature verification recommended in production).",
    response_description="The captured lead",
    tags=["leads"],
    operation_id="webhook_capture",
    responses={
        201: {"description": "Lead captured successfully"},
        400: {"description": "Invalid input or user inactive"},
        404: {"description": "User not found"},
    },
)
def webhook_capture(
    lead_in: LeadCapture,
    user_id: int = Query(..., description="User ID to assign the lead to", gt=0),
    db: Session = Depends(get_db),
) -> Lead:
    """
    Webhook endpoint to receive leads from external sources.

    - **user_id**: User ID to assign the lead to (query parameter, required)
    - **name**: Lead name (required in body)
    - **email**: Lead email (optional in body)
    - **phone**: Lead phone (optional in body)
    - **company**: Company name (optional in body)

    No authentication required. Source is automatically set to "webhook".
    In production, webhook signature verification should be implemented.
    """
    # Validate user_id exists
    from app.services.user_service import UserService

    user = UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is inactive",
        )

    # In production, add webhook signature verification here
    # For now, we'll just validate the input

    try:
        return LeadService.capture(db, lead_in, user_id, source="webhook")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
