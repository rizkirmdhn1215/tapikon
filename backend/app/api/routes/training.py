from fastapi import APIRouter, HTTPException, Request

from app.domain.schemas import TrainingHistoryResponse, TrainingStartRequest, TrainingStatus, ModelType
from app.ml.training.trainer import TrainingManager
from app.repositories.training_repository import TrainingRepository

router = APIRouter()


@router.post("/start")
async def start_training(request: Request, body: TrainingStartRequest):
    manager = TrainingManager.get_instance(request.app.state.db)
    try:
        training_id = await manager.start_training(
            model_type=body.model_type,
            epochs=body.epochs,
            batch_size=body.batch_size,
            learning_rate=body.learning_rate,
            validation_split=body.validation_split,
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

    return {"training_id": training_id, "message": "Training started"}


@router.post("/{training_id}/stop")
async def stop_training(request: Request, training_id: str):
    manager = TrainingManager.get_instance(request.app.state.db)
    stopped = await manager.stop_training(training_id)
    if not stopped:
        raise HTTPException(status_code=404, detail="No running training found")
    return {"message": "Training stop requested"}


@router.get("/history")
async def list_training_history(request: Request, page: int = 1, page_size: int = 20):
    repo = TrainingRepository(request.app.state.db)
    skip = (page - 1) * page_size
    items, total = await repo.list(skip=skip, take=page_size)

    return {
        "items": [
            TrainingHistoryResponse(
                id=t.id,
                model_type=ModelType(t.modelType),
                status=TrainingStatus(t.status),
                epochs=t.epochs,
                batch_size=t.batchSize,
                learning_rate=t.learningRate,
                train_loss=t.trainLoss,
                val_loss=t.valLoss,
                mae=t.mae,
                rmse=t.rmse,
                r2_score=t.r2Score,
                history_json=t.historyJson,
                tensorboard_path=t.tensorboardPath,
                started_at=t.startedAt,
                completed_at=t.completedAt,
                error_message=t.errorMessage,
                created_at=t.createdAt,
            )
            for t in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{training_id}")
async def get_training(request: Request, training_id: str):
    repo = TrainingRepository(request.app.state.db)
    record = await repo.get_by_id(training_id)
    if not record:
        raise HTTPException(status_code=404, detail="Training record not found")

    return TrainingHistoryResponse(
        id=record.id,
        model_type=ModelType(record.modelType),
        status=TrainingStatus(record.status),
        epochs=record.epochs,
        batch_size=record.batchSize,
        learning_rate=record.learningRate,
        train_loss=record.trainLoss,
        val_loss=record.valLoss,
        mae=record.mae,
        rmse=record.rmse,
        r2_score=record.r2Score,
        history_json=record.historyJson,
        tensorboard_path=record.tensorboardPath,
        started_at=record.startedAt,
        completed_at=record.completedAt,
        error_message=record.errorMessage,
        created_at=record.createdAt,
    )
