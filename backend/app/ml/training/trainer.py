"""Training pipeline with TensorBoard support and model versioning."""

import asyncio
import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import numpy as np

from app.core.config import get_settings
from app.domain.schemas import ModelType, TrainingStatus
from app.ml.color_features import ColorFeatures
from app.ml.models.cnn import CNNModel
from app.ml.models.hybrid import HybridModel
from app.ml.models.random_forest import RandomForestModel
from app.ml.preprocessing import preprocess_pipeline
from app.repositories.training_repository import ModelVersionRepository, TrainingRepository
from app.repositories.dataset_repository import DatasetRepository
from app.repositories.system_log_repository import SystemLogRepository

settings = get_settings()


class TrainingManager:
    """Manages async model training jobs with stop support."""

    _instance: Optional["TrainingManager"] = None
    _stop_flags: dict[str, bool] = {}

    def __init__(self, db):
        self.db = db
        self.dataset_repo = DatasetRepository(db)
        self.training_repo = TrainingRepository(db)
        self.model_repo = ModelVersionRepository(db)
        self.log_repo = SystemLogRepository(db)

    @classmethod
    def get_instance(cls, db) -> "TrainingManager":
        if cls._instance is None:
            cls._instance = cls(db)
        return cls._instance

    async def start_training(
        self,
        model_type: ModelType,
        epochs: int = 50,
        batch_size: int = 32,
        learning_rate: float = 0.001,
        validation_split: float = 0.2,
    ) -> str:
        running = await self.training_repo.get_running()
        if running:
            raise ValueError("Training already in progress")

        record = await self.training_repo.create({
            "modelType": model_type.value,
            "status": TrainingStatus.PENDING.value,
            "epochs": epochs,
            "batchSize": batch_size,
            "learningRate": learning_rate,
        })

        self._stop_flags[record.id] = False
        asyncio.create_task(
            self._run_training(
                record.id, model_type, epochs, batch_size, learning_rate, validation_split
            )
        )
        return record.id

    async def stop_training(self, training_id: str) -> bool:
        self._stop_flags[training_id] = True
        record = await self.training_repo.get_by_id(training_id)
        if record and record.status == TrainingStatus.RUNNING.value:
            await self.training_repo.update(training_id, {
                "status": TrainingStatus.STOPPED.value,
                "completedAt": datetime.now(timezone.utc),
            })
            return True
        return False

    def _prepare_dataset(self, datasets) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        images, color_vecs, labels = [], [], []

        for ds in datasets:
            if ds.actualPh is None:
                continue
            try:
                result = preprocess_pipeline(ds.imagePath, save_cropped=False)
                features = ColorFeatures(
                    rgb_mean=ds.rgbMean or [],
                    rgb_std=ds.rgbStd or [],
                    hsv_mean=ds.hsvMean or [],
                    hsv_std=ds.hsvStd or [],
                    lab_mean=ds.labMean or [],
                    lab_std=ds.labStd or [],
                )
                if not ds.rgbMean:
                    from app.ml.color_features import extract_color_features
                    features = extract_color_features(result.resized_image)

                images.append(result.resized_image)
                color_vecs.append(features.to_vector())
                labels.append(ds.actualPh)
            except Exception:
                continue

        if len(labels) < 5:
            raise ValueError("Insufficient labeled dataset (minimum 5 samples required)")

        return (
            np.array(images),
            np.array(color_vecs),
            np.array(labels, dtype=np.float32),
            np.array(labels, dtype=np.float32),
        )

    async def _run_training(
        self,
        training_id: str,
        model_type: ModelType,
        epochs: int,
        batch_size: int,
        learning_rate: float,
        validation_split: float,
    ):
        await self.training_repo.update(training_id, {
            "status": TrainingStatus.RUNNING.value,
            "startedAt": datetime.now(timezone.utc),
        })

        try:
            datasets = await self.dataset_repo.get_all_with_labels()
            images, color_vecs, y, _ = self._prepare_dataset(datasets)

            tb_dir = Path(settings.tensorboard_dir) / f"run_{training_id}"
            tb_dir.mkdir(parents=True, exist_ok=True)
            version = f"v{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
            model_dir = Path(settings.model_dir)
            model_dir.mkdir(parents=True, exist_ok=True)

            metrics = {}
            history_data = {}
            file_path = ""
            start_time = time.perf_counter()

            if model_type == ModelType.RANDOM_FOREST:
                rf = RandomForestModel()
                metrics = rf.train(color_vecs, y, test_size=validation_split)
                file_path = str(model_dir / f"rf_{version}.pkl")
                rf.save(file_path)
                history_data = {"type": "random_forest", "metrics": metrics}

            elif model_type == ModelType.CNN:
                if self._stop_flags.get(training_id):
                    raise InterruptedError("Training stopped by user")

                cnn = CNNModel()
                cnn.build(learning_rate=learning_rate)
                X = images.astype(np.float32) / 255.0

                class StopCallback:
                    def __init__(self, manager, tid):
                        self.manager = manager
                        self.tid = tid

                    def on_epoch_end(self, epoch, logs=None):
                        if self.manager._stop_flags.get(self.tid):
                            raise InterruptedError("Training stopped")

                import tensorflow as tf
                stop_cb = tf.keras.callbacks.LambdaCallback(
                    on_epoch_end=lambda epoch, logs: StopCallback(self, training_id).on_epoch_end(epoch, logs)
                )

                history = cnn.train(
                    X, y,
                    epochs=epochs,
                    batch_size=batch_size,
                    validation_split=validation_split,
                    tensorboard_log_dir=str(tb_dir),
                    callbacks=[stop_cb],
                )
                history_data = {k: [float(v) for v in vals] for k, vals in history.history.items()}
                metrics = {
                    "mae": float(history.history["mae"][-1]),
                    "rmse": float(history.history.get("rmse", [0])[-1]),
                    "r2_score": 0.0,
                }
                val_mae = history.history.get("val_mae", history.history["mae"])
                metrics["val_mae"] = float(val_mae[-1])

                file_path = str(model_dir / f"cnn_{version}.keras")
                cnn.save(file_path)

            elif model_type == ModelType.HYBRID:
                cnn = CNNModel()
                cnn.build(learning_rate=learning_rate)
                X = images.astype(np.float32) / 255.0
                cnn.train(
                    X, y,
                    epochs=min(epochs, 30),
                    batch_size=batch_size,
                    validation_split=validation_split,
                    tensorboard_log_dir=str(tb_dir),
                )
                hybrid = HybridModel(cnn)
                metrics = hybrid.train(images, color_vecs, y, test_size=validation_split)
                rf_path = str(model_dir / f"hybrid_rf_{version}.pkl")
                cnn_path = str(model_dir / f"hybrid_cnn_{version}.keras")
                hybrid.save(rf_path, cnn_path)
                file_path = json.dumps({"regressor": rf_path, "cnn": cnn_path})
                history_data = {"type": "hybrid", "metrics": metrics}

            inference_ms = (time.perf_counter() - start_time) * 1000 / max(len(y), 1)
            model_size = Path(file_path.split('"')[1] if file_path.startswith("{") else file_path)
            if not model_size.exists() and file_path.startswith("{"):
                paths = json.loads(file_path)
                size = sum(Path(p).stat().st_size for p in paths.values() if Path(p).exists())
            else:
                size = model_size.stat().st_size if model_size.exists() else 0

            model_version = await self.model_repo.create({
                "version": version,
                "modelType": model_type.value,
                "filePath": file_path,
                "modelSizeMb": size / (1024 * 1024),
                "mae": metrics.get("mae"),
                "rmse": metrics.get("rmse"),
                "r2Score": metrics.get("r2_score"),
                "inferenceMs": inference_ms,
                "trainedAt": datetime.now(timezone.utc),
                "metadata": metrics,
            })

            await self.model_repo.set_active(model_version.id, model_type.value)

            await self.training_repo.update(training_id, {
                "status": TrainingStatus.COMPLETED.value,
                "trainLoss": metrics.get("train_loss"),
                "valLoss": metrics.get("val_loss"),
                "mae": metrics.get("mae"),
                "rmse": metrics.get("rmse"),
                "r2Score": metrics.get("r2_score"),
                "historyJson": history_data,
                "tensorboardPath": str(tb_dir),
                "modelVersionId": model_version.id,
                "completedAt": datetime.now(timezone.utc),
            })

            await self.log_repo.create("INFO", "training", f"Training completed: {model_type.value}", metrics)

        except InterruptedError:
            await self.training_repo.update(training_id, {
                "status": TrainingStatus.STOPPED.value,
                "completedAt": datetime.now(timezone.utc),
            })
        except Exception as e:
            await self.training_repo.update(training_id, {
                "status": TrainingStatus.FAILED.value,
                "errorMessage": str(e),
                "completedAt": datetime.now(timezone.utc),
            })
            await self.log_repo.create("ERROR", "training", str(e))
        finally:
            self._stop_flags.pop(training_id, None)
