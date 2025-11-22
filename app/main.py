from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings

app = FastAPI(
    title="Lead Capture SaaS API",
    description="""
    ## Multi-tenant SaaS Platform for Lead Generation and Client Management

    A comprehensive REST API for managing leads, clients, landing pages, and user settings in a multi-tenant environment.

    ### Features

    * 🔐 **Authentication**: JWT-based authentication with access and refresh tokens
    * 👥 **User Management**: User registration, login, password reset, and settings
    * 🏢 **Client Management**: Full CRUD operations for clients with API token generation
    * 📋 **Lead Management**: Capture, track, and manage leads with advanced filtering
    * 📄 **Landing Pages**: Create and manage landing page configurations
    * 📊 **Dashboard**: Analytics and statistics for leads
    * 🔑 **Client Portal**: Token-based API access for clients to view their leads

    ### Authentication

    Most endpoints require authentication via JWT Bearer token. Include the token in the Authorization header:
    ```
    Authorization: Bearer <access_token>
    ```

    ### Multi-Tenant Architecture

    All data is isolated per user. Users can only access their own clients, leads, and landing pages.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    contact={
        "name": "API Support",
        "email": "support@leadcapture.com",
    },
    license_info={
        "name": "MIT",
    },
    servers=[
        {
            "url": "http://localhost:8000",
            "description": "Development server",
        },
        {
            "url": "https://api.leadcapture.com",
            "description": "Production server",
        },
    ],
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get(
    "/",
    summary="Root endpoint",
    description="API root endpoint with basic information and links to documentation.",
    tags=["general"],
    operation_id="root",
    responses={
        200: {
            "description": "API information",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Lead Capture SaaS API",
                        "version": "1.0.0",
                        "docs": "/docs",
                    }
                }
            },
        },
    },
)
def root() -> dict[str, str]:
    """
    Root endpoint.

    Returns basic API information and links to documentation.
    """
    return {
        "message": "Lead Capture SaaS API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get(
    "/health",
    summary="Health check",
    description="Health check endpoint for monitoring and load balancers.",
    tags=["general"],
    operation_id="health_check",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {"application/json": {"example": {"status": "healthy"}}},
        },
    },
)
def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns the health status of the API service.
    Used by monitoring systems and load balancers.
    """
    return {"status": "healthy"}
