from fastapi import APIRouter, HTTPException, Request

from app.domain.schemas import ModelType, ModelVersionResponse
from app.repositories.training_repository import ModelVersionRepository

router = APIRouter()


@router.get("", response_model=list[ModelVersionResponse])
async def list_models(request: Request):
    repo = ModelVersionRepository(request.app.state.db)
    models = await repo.list()
    return [
        ModelVersionResponse(
            id=m.id,
            version=m.version,
            model_type=ModelType(m.modelType),
            file_path=m.filePath,
            model_size_mb=m.modelSizeMb,
            mae=m.mae,
            rmse=m.rmse,
            r2_score=m.r2Score,
            inference_ms=m.inferenceMs,
            is_active=m.isActive,
            trained_at=m.trainedAt,
            created_at=m.createdAt,
        )
        for m in models
    ]


@router.post("/{version_id}/activate")
async def activate_model(request: Request, version_id: str):
    repo = ModelVersionRepository(request.app.state.db)
    model = await repo.get_by_id(version_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model version not found")

    updated = await repo.set_active(version_id, model.modelType)
    return {"message": f"Model {updated.version} activated", "version": updated.version}
