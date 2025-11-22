from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app.core.dependencies import get_client_by_token
from app.db.session import get_db
from app.models.client import Client
from app.schemas.lead import Lead as LeadSchema
from app.services.client_service import ClientService

router = APIRouter()


@router.get(
    "/leads",
    response_model=list[LeadSchema],
    summary="Get client leads (client portal)",
    description="Get all leads assigned to the authenticated client. Authenticated via client API token (not JWT).",
    response_description="List of leads for the client",
    tags=["client-portal"],
    operation_id="get_client_portal_leads",
    responses={
        200: {"description": "List of leads"},
        401: {"description": "Invalid or missing API token"},
        403: {"description": "Client account inactive or deleted"},
    },
)
def get_client_portal_leads(
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    client: Client = Depends(get_client_by_token),
    db: Session = Depends(get_db),
) -> list[LeadSchema]:
    """
    Get all leads assigned to the authenticated client (via API token).

    - **skip**: Pagination offset (query parameter)
    - **limit**: Maximum number of results (query parameter)

    Authentication: Use client API token in Authorization header:
    ```
    Authorization: Bearer <client_api_token>
    ```

    The client API token is obtained from the `/clients/{client_id}/generate-token` endpoint.
    """
    if client.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid client",
        )
    return ClientService.get_leads(db, client.id, client.user_id)
