from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class ModelType(str, Enum):
    RANDOM_FOREST = "RANDOM_FOREST"
    CNN = "CNN"
    HYBRID = "HYBRID"


class TrainingStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    STOPPED = "STOPPED"


class EndpointStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    APPROACHING_ENDPOINT = "APPROACHING_ENDPOINT"
    ENDPOINT_REACHED = "ENDPOINT_REACHED"
    OVER_TITRATED = "OVER_TITRATED"


class EndpointStatusLabel(str, Enum):
    NOT_STARTED = "Not Started"
    APPROACHING_ENDPOINT = "Approaching Endpoint"
    ENDPOINT_REACHED = "Endpoint Reached"
    OVER_TITRATED = "Over Titrated"


ENDPOINT_STATUS_LABELS = {
    EndpointStatus.NOT_STARTED: "Not Started",
    EndpointStatus.APPROACHING_ENDPOINT: "Approaching Endpoint",
    EndpointStatus.ENDPOINT_REACHED: "Endpoint Reached",
    EndpointStatus.OVER_TITRATED: "Over Titrated",
}


class DatasetCreate(BaseModel):
    solution_name: str = Field(..., min_length=1)
    indicator_type: str = Field(..., min_length=1)
    actual_ph: Optional[float] = Field(None, ge=0, le=14)
    lighting_condition: Optional[str] = None
    camera_angle: Optional[str] = None
    distance_cm: Optional[float] = Field(None, ge=0)


class DatasetUpdate(BaseModel):
    solution_name: Optional[str] = None
    indicator_type: Optional[str] = None
    actual_ph: Optional[float] = Field(None, ge=0, le=14)
    lighting_condition: Optional[str] = None
    camera_angle: Optional[str] = None
    distance_cm: Optional[float] = Field(None, ge=0)


class ColorFeatures(BaseModel):
    rgb_mean: list[float]
    rgb_std: list[float]
    hsv_mean: list[float]
    hsv_std: list[float]
    lab_mean: list[float]
    lab_std: list[float]


class DatasetResponse(BaseModel):
    id: str
    image_path: str
    solution_name: str
    indicator_type: str
    actual_ph: Optional[float]
    lighting_condition: Optional[str]
    camera_angle: Optional[str]
    distance_cm: Optional[float]
    rgb_mean: Optional[Any]
    rgb_std: Optional[Any]
    hsv_mean: Optional[Any]
    hsv_std: Optional[Any]
    lab_mean: Optional[Any]
    lab_std: Optional[Any]
    cropped_image_path: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DatasetListResponse(BaseModel):
    items: list[DatasetResponse]
    total: int
    page: int
    page_size: int


class PredictionResponse(BaseModel):
    id: str
    predicted_ph: float
    confidence: float
    endpoint_status: str
    model_version: str
    model_type: ModelType
    inference_time_ms: Optional[float]
    image_path: Optional[str] = None
    created_at: Optional[datetime] = None


class PredictionRequest(BaseModel):
    model_type: ModelType = ModelType.CNN


class TrainingStartRequest(BaseModel):
    model_type: ModelType
    epochs: int = Field(50, ge=1, le=500)
    batch_size: int = Field(32, ge=1, le=256)
    learning_rate: float = Field(0.001, gt=0, le=1)
    validation_split: float = Field(0.2, gt=0, lt=1)


class TrainingHistoryResponse(BaseModel):
    id: str
    model_type: ModelType
    status: TrainingStatus
    epochs: int
    batch_size: int
    learning_rate: Optional[float]
    train_loss: Optional[float]
    val_loss: Optional[float]
    mae: Optional[float]
    rmse: Optional[float]
    r2_score: Optional[float]
    history_json: Optional[Any]
    tensorboard_path: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    created_at: datetime


class ModelVersionResponse(BaseModel):
    id: str
    version: str
    model_type: ModelType
    file_path: str
    model_size_mb: Optional[float]
    mae: Optional[float]
    rmse: Optional[float]
    r2_score: Optional[float]
    inference_ms: Optional[float]
    is_active: bool
    trained_at: Optional[datetime]
    created_at: datetime


class DashboardStats(BaseModel):
    total_dataset: int
    total_predictions: int
    total_models: int
    best_accuracy: Optional[float]
    latest_training: Optional[TrainingHistoryResponse]


class EndpointConfigUpdate(BaseModel):
    endpoint_ph_min: float = Field(6.8, ge=0, le=14)
    endpoint_ph_max: float = Field(7.2, ge=0, le=14)
    approaching_ph_min: float = Field(6.0, ge=0, le=14)
    approaching_ph_max: float = Field(8.0, ge=0, le=14)
    over_titrated_ph: float = Field(8.5, ge=0, le=14)
    under_titrated_ph: float = Field(5.5, ge=0, le=14)


class EndpointConfigResponse(BaseModel):
    id: str
    name: str
    endpoint_ph_min: float
    endpoint_ph_max: float
    approaching_ph_min: float
    approaching_ph_max: float
    over_titrated_ph: float
    under_titrated_ph: float
    is_active: bool


class EvaluationMetric(BaseModel):
    model_type: ModelType
    model_version: str
    mae: float
    rmse: float
    r2_score: float
    inference_time_ms: float
    model_size_mb: float


class EvaluationComparisonResponse(BaseModel):
    metrics: list[EvaluationMetric]
    best_model: Optional[str]
    generated_at: datetime
