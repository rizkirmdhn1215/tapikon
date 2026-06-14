"""Inference service for pH prediction across all model types."""

import json
import time
import uuid
from pathlib import Path

import numpy as np

from app.core.config import get_settings
from app.domain.schemas import ModelType, ENDPOINT_STATUS_LABELS
from app.ml.color_features import extract_color_features
from app.ml.endpoint.detector import EndpointDetector, EndpointRules
from app.ml.models.cnn import CNNModel
from app.ml.models.hybrid import HybridModel
from app.ml.models.random_forest import RandomForestModel
from app.ml.preprocessing import preprocess_pipeline
from app.repositories.prediction_repository import PredictionRepository
from app.repositories.training_repository import ModelVersionRepository
from app.repositories.system_log_repository import EndpointConfigRepository

settings = get_settings()


class InferenceService:
    def __init__(self, db):
        self.db = db
        self.prediction_repo = PredictionRepository(db)
        self.model_repo = ModelVersionRepository(db)
        self.endpoint_repo = EndpointConfigRepository(db)
        self._model_cache: dict = {}

    async def _get_endpoint_detector(self) -> EndpointDetector:
        config = await self.endpoint_repo.get_active()
        rules = EndpointRules.from_config(config)
        return EndpointDetector(rules)

    def _load_model(self, model_version):
        cache_key = model_version.id
        if cache_key in self._model_cache:
            return self._model_cache[cache_key]

        model_type = model_version.modelType
        path = model_version.filePath

        if model_type == ModelType.RANDOM_FOREST.value:
            model = RandomForestModel()
            model.load(path)
        elif model_type == ModelType.CNN.value:
            model = CNNModel()
            model.load(path)
        elif model_type == ModelType.HYBRID.value:
            paths = json.loads(path) if path.startswith("{") else {"regressor": path, "cnn": path}
            model = HybridModel()
            model.load(paths["regressor"], paths["cnn"])
        else:
            raise ValueError(f"Unknown model type: {model_type}")

        self._model_cache[cache_key] = (model, model_type)
        return model, model_type

    async def predict(
        self,
        image_path: str,
        model_type: ModelType = ModelType.CNN,
        save_upload: bool = True,
    ) -> dict:
        model_version = await self.model_repo.get_active(model_type.value)
        if not model_version:
            raise ValueError(f"No active model found for type: {model_type.value}")

        output_dir = Path(settings.upload_dir) / "processed"
        result = preprocess_pipeline(image_path, output_dir=output_dir, save_cropped=True)
        color_features = extract_color_features(result.resized_image)

        model, mtype = self._load_model(model_version)
        detector = await self._get_endpoint_detector()

        start = time.perf_counter()

        if mtype == ModelType.RANDOM_FOREST.value:
            predicted_ph = model.predict_single(color_features.to_vector())
        elif mtype == ModelType.CNN.value:
            predicted_ph = model.predict_single(result.resized_image)
        elif mtype == ModelType.HYBRID.value:
            predicted_ph = model.predict(result.resized_image, color_features.to_vector())
        else:
            raise ValueError(f"Unsupported model: {mtype}")

        inference_ms = (time.perf_counter() - start) * 1000
        endpoint_status = detector.detect(predicted_ph)
        confidence = detector.compute_confidence(predicted_ph, endpoint_status)

        prediction = await self.prediction_repo.create({
            "imagePath": image_path,
            "predictedPh": round(predicted_ph, 2),
            "confidence": round(confidence, 1),
            "endpointStatus": endpoint_status.value,
            "modelVersionId": model_version.id,
            "modelType": model_type.value,
            "inferenceTimeMs": round(inference_ms, 2),
            "metadata": {
                "color_features": color_features.to_dict(),
                "crop_bbox": result.crop_bbox,
            },
        })

        return {
            "id": prediction.id,
            "predicted_ph": round(predicted_ph, 2),
            "confidence": round(confidence, 1),
            "endpoint_status": ENDPOINT_STATUS_LABELS.get(endpoint_status, endpoint_status.value),
            "model_version": model_version.version,
            "model_type": model_type.value,
            "inference_time_ms": round(inference_ms, 2),
            "image_path": image_path,
        }
