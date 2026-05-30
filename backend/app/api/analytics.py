from fastapi import APIRouter

from app.services.analytics import analytics_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("")
async def get_analytics() -> dict:
    return analytics_service.snapshot()
