from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.client import Client, ClientCreate, ClientUpdate
from app.schemas.lead import Lead
from app.services.client_service import ClientService

router = APIRouter()


@router.post(
    "",
    response_model=Client,
    status_code=status.HTTP_201_CREATED,
    summary="Create client",
    description="Create a new client for the authenticated user.",
    response_description="The created client",
    tags=["clients"],
    operation_id="create_client",
    responses={
        201: {"description": "Client created successfully"},
        400: {"description": "Invalid input data"},
    },
)
def create_client(
    client_in: ClientCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Client:
    """
    Create a new client.

    - **name**: Client name (required)
    - **email**: Client email (optional)
    - **phone**: Client phone (optional)
    - **status**: Client status (default: "active", options: active, inactive, archived)
    - **notes**: Additional notes (optional)

    Returns the created client.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return ClientService.create(db, client_in, current_user.id)


@router.get(
    "",
    response_model=list[Client],
    summary="List clients",
    description="Get all clients for the authenticated user with pagination.",
    response_description="List of clients",
    tags=["clients"],
    operation_id="list_clients",
    responses={
        200: {"description": "List of clients"},
    },
)
def get_clients(
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Client]:
    """
    Get all clients for the current user.

    Supports pagination with **skip** and **limit** parameters.
    Returns only active (non-deleted) clients.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return ClientService.get_all(db, current_user.id, skip=skip, limit=limit)


@router.get(
    "/{client_id}",
    response_model=Client,
    summary="Get client by ID",
    description="Get a specific client by its ID. User must own the client.",
    response_description="Client details",
    tags=["clients"],
    operation_id="get_client",
    responses={
        200: {"description": "Client found"},
        404: {"description": "Client not found"},
    },
)
def get_client(
    client_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Client:
    """
    Get a specific client by ID.

    - **client_id**: Client ID (path parameter)

    Returns the client if it exists and belongs to the authenticated user.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    client = ClientService.get_by_id(db, client_id, current_user.id)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found",
        )
    return client


@router.patch(
    "/{client_id}",
    response_model=Client,
    summary="Update client",
    description="Update a client. Only provided fields will be updated.",
    response_description="Updated client",
    tags=["clients"],
    operation_id="update_client",
    responses={
        200: {"description": "Client updated successfully"},
        404: {"description": "Client not found"},
    },
)
def update_client(
    client_id: int,
    client_in: ClientUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Client:
    """
    Update a client.

    - **client_id**: Client ID (path parameter)
    - All fields in request body are optional - only provided fields will be updated

    Returns the updated client.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return ClientService.update(db, client_id, client_in, current_user.id)


@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete client",
    description="Soft delete a client. The client is marked as deleted but not removed from the database.",
    tags=["clients"],
    operation_id="delete_client",
    responses={
        204: {"description": "Client deleted successfully"},
        404: {"description": "Client not found"},
    },
)
def delete_client(
    client_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """
    Soft delete a client.

    - **client_id**: Client ID (path parameter)

    Performs a soft delete - the client is marked as deleted but remains in the database.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    ClientService.delete(db, client_id, current_user.id)
    return None


@router.get(
    "/{client_id}/leads",
    response_model=list[Lead],
    summary="Get client leads",
    description="Get all leads assigned to a specific client.",
    response_description="List of leads for the client",
    tags=["clients"],
    operation_id="get_client_leads",
    responses={
        200: {"description": "List of leads"},
        404: {"description": "Client not found"},
    },
)
def get_client_leads(
    client_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Lead]:
    """
    Get all leads assigned to a specific client.

    - **client_id**: Client ID (path parameter)

    Returns all active leads assigned to the specified client.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    return ClientService.get_leads(db, client_id, current_user.id)


@router.post(
    "/{client_id}/generate-token",
    status_code=status.HTTP_200_OK,
    summary="Generate client API token",
    description="Generate a secure API token for a client to access the client portal. If a token already exists, it will be regenerated.",
    response_description="API token",
    tags=["clients"],
    operation_id="generate_client_token",
    responses={
        200: {
            "description": "Token generated successfully",
            "content": {
                "application/json": {"example": {"api_token": "sb_client_abc123xyz789..."}}
            },
        },
        404: {"description": "Client not found"},
    },
)
def generate_client_token(
    client_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """
    Generate API token for client portal access.

    - **client_id**: Client ID (path parameter)

    Generates a secure, unique API token that the client can use to authenticate
    and access their leads via the client portal endpoints.
    If a token already exists, it will be regenerated.
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user",
        )
    api_token = ClientService.generate_api_token(db, client_id, current_user.id)
    return {"api_token": api_token}
