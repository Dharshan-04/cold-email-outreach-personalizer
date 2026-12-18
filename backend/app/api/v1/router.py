from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    batch,
    campaigns,
    emails,
    generation,
    health,
    prospects,
    providers,
    settings,
)


api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(generation.router)
api_router.include_router(providers.router)
api_router.include_router(prospects.router)
api_router.include_router(emails.router)
api_router.include_router(campaigns.router)
api_router.include_router(batch.router)
api_router.include_router(settings.router)
