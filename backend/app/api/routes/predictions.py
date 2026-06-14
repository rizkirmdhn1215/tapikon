import uuid
from pathlib import Path
from typing import Optional

import aiofiles
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from app.core.config import get_settings
from app.domain.schemas import ENDPOINT_STATUS_LABELS, ModelType, PredictionResponse
from app.ml.inference.predictor import InferenceService
from app.repositories.prediction_repository import PredictionRepository

router = APIRouter()
settings = get_settings()


@router.post("/predict", response_model=PredictionResponse)
async def predict_ph(
    request: Request,
    file: UploadFile = File(...),
    model_type: ModelType = Form(ModelType.CNN),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    upload_dir = Path(settings.upload_dir) / "predictions"
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename or "image.jpg").suffix or ".jpg"
    file_path = upload_dir / f"{uuid.uuid4().hex}{ext}"

    content = await file.read()
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    service = InferenceService(request.app.state.db)
    try:
        result = await service.predict(str(file_path), model_type=model_type)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return PredictionResponse(
        id=result["id"],
        predicted_ph=result["predicted_ph"],
        confidence=result["confidence"],
        endpoint_status=result["endpoint_status"],
        model_version=result["model_version"],
        model_type=model_type,
        inference_time_ms=result.get("inference_time_ms"),
        image_path=result.get("image_path"),
    )


@router.get("")
async def list_predictions(request: Request, page: int = 1, page_size: int = 20):
    repo = PredictionRepository(request.app.state.db)
    skip = (page - 1) * page_size
    items, total = await repo.list(skip=skip, take=page_size)

    return {
        "items": [
            {
                "id": p.id,
                "predicted_ph": p.predictedPh,
                "confidence": p.confidence,
                "endpoint_status": ENDPOINT_STATUS_LABELS.get(p.endpointStatus, p.endpointStatus),
                "model_version": p.modelVersion.version if p.modelVersion else "unknown",
                "model_type": p.modelType,
                "inference_time_ms": p.inferenceTimeMs,
                "created_at": p.createdAt.isoformat(),
            }
            for p in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{prediction_id}")
async def get_prediction(request: Request, prediction_id: str):
    repo = PredictionRepository(request.app.state.db)
    prediction = await repo.get_by_id(prediction_id)
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")

    return {
        "id": prediction.id,
        "predicted_ph": prediction.predictedPh,
        "confidence": prediction.confidence,
        "endpoint_status": ENDPOINT_STATUS_LABELS.get(
            prediction.endpointStatus, prediction.endpointStatus
        ),
        "model_version": prediction.modelVersion.version if prediction.modelVersion else "unknown",
        "model_type": prediction.modelType,
        "inference_time_ms": prediction.inferenceTimeMs,
        "image_path": prediction.imagePath,
        "metadata": prediction.metadata,
        "created_at": prediction.createdAt.isoformat(),
    }
