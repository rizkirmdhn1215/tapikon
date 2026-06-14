# REST API Documentation

Base URL: `http://localhost:8000`

Interactive docs: `/docs` (Swagger UI) | `/redoc` (ReDoc)

---

## Health

### `GET /health`

```json
{ "status": "healthy", "service": "pikon-backend" }
```

---

## Dashboard

### `GET /api/v1/dashboard/stats`

Returns aggregate statistics.

**Response:**
```json
{
  "total_dataset": 120,
  "total_predictions": 450,
  "total_models": 6,
  "best_accuracy": 0.9823,
  "latest_training": { ... }
}
```

---

## Datasets

### `POST /api/v1/datasets/upload`

Upload titration image with metadata (multipart/form-data).

| Field | Type | Required |
|-------|------|----------|
| file | image | Yes |
| solution_name | string | Yes |
| indicator_type | string | Yes |
| actual_ph | float | No |
| lighting_condition | string | No |
| camera_angle | string | No |
| distance_cm | float | No |

**Pipeline:** resize → white balance → brightness norm → region detect → crop → color feature extraction → save.

### `GET /api/v1/datasets`

Query: `page`, `page_size`, `solution_name`

### `GET /api/v1/datasets/{id}`

### `PUT /api/v1/datasets/{id}`

### `DELETE /api/v1/datasets/{id}`

### `GET /api/v1/datasets/export/csv`

Export full dataset metadata as CSV.

---

## Predictions

### `POST /api/v1/predictions/predict`

Multipart: `file` (image), `model_type` (`RANDOM_FOREST` | `CNN` | `HYBRID`)

**Response:**
```json
{
  "predicted_ph": 7.12,
  "confidence": 94.5,
  "endpoint_status": "Approaching Endpoint",
  "model_version": "v20250614_120000",
  "model_type": "CNN",
  "inference_time_ms": 45.2
}
```

### `GET /api/v1/predictions`

### `GET /api/v1/predictions/{id}`

---

## Training

### `POST /api/v1/training/start`

```json
{
  "model_type": "CNN",
  "epochs": 50,
  "batch_size": 32,
  "learning_rate": 0.001,
  "validation_split": 0.2
}
```

### `POST /api/v1/training/{id}/stop`

### `GET /api/v1/training/history`

### `GET /api/v1/training/{id}`

TensorBoard logs stored at `TENSORBOARD_DIR/run_{training_id}/`.

---

## Models

### `GET /api/v1/models`

List all model versions with metrics.

### `POST /api/v1/models/{id}/activate`

Set model as active for its type.

---

## Evaluation

### `GET /api/v1/evaluation/compare`

Auto-generates comparison table:

| Metric | Description |
|--------|-------------|
| MAE | Mean Absolute Error |
| RMSE | Root Mean Square Error |
| R² | Coefficient of determination |
| inference_time_ms | Average inference latency |
| model_size_mb | Stored model file size |

---

## Endpoint Config

### `GET /api/v1/endpoint-config`

### `PUT /api/v1/endpoint-config`

```json
{
  "endpoint_ph_min": 6.8,
  "endpoint_ph_max": 7.2,
  "approaching_ph_min": 6.0,
  "approaching_ph_max": 8.0,
  "over_titrated_ph": 8.5,
  "under_titrated_ph": 5.5
}
```

**Endpoint Status Rules:**

| Status | Condition |
|--------|-----------|
| Not Started | pH < under_titrated_ph |
| Approaching Endpoint | pH in approaching range |
| Endpoint Reached | pH in [endpoint_ph_min, endpoint_ph_max] |
| Over Titrated | pH ≥ over_titrated_ph |

---

## Error Responses

```json
{ "detail": "Error message" }
```

HTTP codes: `400` Bad Request | `404` Not Found | `409` Conflict | `500` Server Error
