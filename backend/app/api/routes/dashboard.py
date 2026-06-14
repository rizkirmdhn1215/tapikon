from fastapi import APIRouter, Depends, Request

from app.services.dashboard_service import DashboardService
from app.domain.schemas import DashboardStats

router = APIRouter()


def get_db(request: Request):
    return request.app.state.db


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(request: Request):
    service = DashboardService(request.app.state.db)
    return await service.get_stats()
