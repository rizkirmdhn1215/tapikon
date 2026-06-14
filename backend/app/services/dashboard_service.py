from datetime import datetime, timezone
from typing import Optional

from app.domain.schemas import (
    DashboardStats,
    EvaluationComparisonResponse,
    EvaluationMetric,
    ModelType,
    TrainingHistoryResponse,
)
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.prediction_repository import PredictionRepository
from app.repositories.training_repository import ModelVersionRepository, TrainingRepository


class DashboardService:
    def __init__(self, db):
        self.dataset_repo = DatasetRepository(db)
        self.prediction_repo = PredictionRepository(db)
        self.model_repo = ModelVersionRepository(db)
        self.training_repo = TrainingRepository(db)

    async def get_stats(self) -> DashboardStats:
        total_dataset = await self.dataset_repo.count()
        total_predictions = await self.prediction_repo.count()
        total_models = await self.model_repo.count()
        best = await self.model_repo.get_best_r2()
        latest = await self.training_repo.get_latest()

        return DashboardStats(
            total_dataset=total_dataset,
            total_predictions=total_predictions,
            total_models=total_models,
            best_accuracy=best.r2Score if best else None,
            latest_training=self._training_response(latest) if latest else None,
        )

    @staticmethod
    def _training_response(record) -> TrainingHistoryResponse:
        return TrainingHistoryResponse(
            id=record.id,
            model_type=ModelType(record.modelType),
            status=record.status,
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


class EvaluationService:
    def __init__(self, db):
        self.model_repo = ModelVersionRepository(db)

    async def compare_models(self) -> EvaluationComparisonResponse:
        models = await self.model_repo.list()
        metrics = []

        for m in models:
            if m.mae is None:
                continue
            metrics.append(EvaluationMetric(
                model_type=ModelType(m.modelType),
                model_version=m.version,
                mae=m.mae or 0,
                rmse=m.rmse or 0,
                r2_score=m.r2Score or 0,
                inference_time_ms=m.inferenceMs or 0,
                model_size_mb=m.modelSizeMb or 0,
            ))

        best = max(metrics, key=lambda x: x.r2_score, default=None)
        return EvaluationComparisonResponse(
            metrics=metrics,
            best_model=best.model_version if best else None,
            generated_at=datetime.now(timezone.utc),
        )
