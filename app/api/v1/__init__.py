from fastapi import APIRouter

from app.api.v1 import auth, client_portal, clients, dashboard, landing_pages, leads, settings

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(leads.router, prefix="/leads", tags=["leads"])
api_router.include_router(clients.router, prefix="/clients", tags=["clients"])
api_router.include_router(landing_pages.router, prefix="/landing-pages", tags=["landing-pages"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(client_portal.router, prefix="/client-portal", tags=["client-portal"])
api_router.include_router(settings.router, prefix="/settings", tags=["settings"])
