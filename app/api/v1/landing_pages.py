from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.landing_page import LandingPage, LandingPageCreate, LandingPageUpdate
from app.services.landing_page_service import LandingPageService

router = APIRouter()


@router.post(
    "",
    response_model=LandingPage,
    status_code=status.HTTP_201_CREATED,
    summary="Create landing page",
    description="Create a new landing page configuration for lead capture forms.",
    response_description="The created landing page",
    tags=["landing-pages"],
    operation_id="create_landing_page",
    responses={
        201: {"description": "Landing page created successfully"},
        400: {"description": "Invalid input data or slug already exists"},
    },
)
def create_landing_page(
    page_in: LandingPageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LandingPage:
    """
    Create a new landing page.

    - **name**: Landing page name (required)
    - **slug**: Unique URL slug (required, lowercase alphanumeric with hyphens/underscores)
    - **title**: Page title (optional)
    - **description**: Page description (optional)
    - **form_config**: Form configuration JSON (optional)
    - **styling**: Styling configuration JSON (optional)
    - **is_active**: Whether the page is active (default: true)

    Returns the created landing page.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return LandingPageService.create(db, page_in, current_user.id)


@router.get(
    "",
    response_model=list[LandingPage],
    summary="List landing pages",
    description="Get all landing pages for the authenticated user with pagination.",
    response_description="List of landing pages",
    tags=["landing-pages"],
    operation_id="list_landing_pages",
    responses={
        200: {"description": "List of landing pages"},
    },
)
def get_landing_pages(
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[LandingPage]:
    """
    Get all landing pages for the current user.

    Supports pagination with **skip** and **limit** parameters.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return LandingPageService.get_all(db, current_user.id, skip=skip, limit=limit)


@router.get(
    "/{page_id}",
    response_model=LandingPage,
    summary="Get landing page by ID",
    description="Get a specific landing page by its ID. User must own the page.",
    response_description="Landing page details",
    tags=["landing-pages"],
    operation_id="get_landing_page",
    responses={
        200: {"description": "Landing page found"},
        404: {"description": "Landing page not found"},
    },
)
def get_landing_page(
    page_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LandingPage:
    """
    Get a specific landing page by ID.

    - **page_id**: Landing page ID (path parameter)

    Returns the landing page if it exists and belongs to the authenticated user.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    page = LandingPageService.get_by_id(db, page_id, current_user.id)
    if not page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Landing page not found",
        )
    return page


@router.get(
    "/public/{slug}",
    response_model=LandingPage,
    summary="Get landing page by slug (public)",
    description="Get a landing page by its slug. Public access - no authentication required. Only returns active pages.",
    response_description="Landing page details",
    tags=["landing-pages"],
    operation_id="get_landing_page_by_slug",
    responses={
        200: {"description": "Landing page found"},
        404: {"description": "Landing page not found or inactive"},
    },
)
def get_landing_page_by_slug(
    slug: str,
    db: Session = Depends(get_db),
) -> LandingPage:
    """
    Get a landing page by slug (public access).

    - **slug**: Landing page slug (path parameter)

    Public endpoint - no authentication required.
    Only returns active landing pages.
    """
    page = LandingPageService.get_by_slug(db, slug)
    if not page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Landing page not found",
        )
    return page


@router.patch(
    "/{page_id}",
    response_model=LandingPage,
    summary="Update landing page",
    description="Update a landing page. Only provided fields will be updated.",
    response_description="Updated landing page",
    tags=["landing-pages"],
    operation_id="update_landing_page",
    responses={
        200: {"description": "Landing page updated successfully"},
        404: {"description": "Landing page not found"},
    },
)
def update_landing_page(
    page_id: int,
    page_in: LandingPageUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> LandingPage:
    """
    Update a landing page.

    - **page_id**: Landing page ID (path parameter)
    - All fields in request body are optional - only provided fields will be updated

    Returns the updated landing page.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return LandingPageService.update(db, page_id, page_in, current_user.id)


@router.delete(
    "/{page_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete landing page",
    description="Delete a landing page permanently.",
    tags=["landing-pages"],
    operation_id="delete_landing_page",
    responses={
        204: {"description": "Landing page deleted successfully"},
        404: {"description": "Landing page not found"},
    },
)
def delete_landing_page(
    page_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """
    Delete a landing page.

    - **page_id**: Landing page ID (path parameter)

    Permanently deletes the landing page from the database.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    LandingPageService.delete(db, page_id, current_user.id)
    return None
