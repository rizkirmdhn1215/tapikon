from fastapi import APIRouter, Request

from app.services.dashboard_service import EvaluationService

router = APIRouter()


@router.get("/compare")
async def compare_models(request: Request):
    service = EvaluationService(request.app.state.db)
    return await service.compare_models()
