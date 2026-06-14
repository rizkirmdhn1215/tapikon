# Evaluation Workflow

## Overview

Systematic comparison of three models for thesis research publication.

| Model | ID | Input |
|-------|-----|-------|
| Random Forest | Model 1 | 18-dim color features (RGB+HSV+LAB) |
| CNN | Model 2 | 224×224 RGB image |
| Hybrid | Model 3 | CNN features + color features |

---

## Metrics

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **MAE** | `(1/n) Σ|y - ŷ|` | Average absolute pH error |
| **RMSE** | `√((1/n) Σ(y - ŷ)²)` | Penalizes large errors |
| **R²** | `1 - SS_res/SS_tot` | Variance explained (higher = better) |
| **Inference Time** | ms per prediction | Deployment feasibility |
| **Model Size** | MB on disk | Mobile/edge constraints |

---

## Workflow Steps

### 1. Prepare Dataset

```bash
# Upload ≥50 labeled images via Dataset Manager
# Ensure actual_ph is recorded for all training samples
```

Split: 80% train / 20% validation (automatic in training module).

### 2. Train All Three Models

Via UI (`/training`) or API:

```bash
# Model 1: Random Forest
curl -X POST http://localhost:8000/api/v1/training/start \
  -H "Content-Type: application/json" \
  -d '{"model_type":"RANDOM_FOREST","epochs":1,"batch_size":32,"learning_rate":0.001}'

# Model 2: CNN
curl -X POST http://localhost:8000/api/v1/training/start \
  -H "Content-Type: application/json" \
  -d '{"model_type":"CNN","epochs":50,"batch_size":32,"learning_rate":0.001}'

# Model 3: Hybrid
curl -X POST http://localhost:8000/api/v1/training/start \
  -H "Content-Type: application/json" \
  -d '{"model_type":"HYBRID","epochs":50,"batch_size":32,"learning_rate":0.001}'
```

### 3. Monitor Training

- Check `/training` for status, MAE, RMSE, R²
- TensorBoard: `tensorboard --logdir=backend/tensorboard`

### 4. Generate Comparison

```bash
curl http://localhost:8000/api/v1/evaluation/compare
```

Or use `/evaluation` page in frontend.

### 5. Analyze Results

Example comparison table:

| Model | MAE ↓ | RMSE ↓ | R² ↑ | Inference (ms) ↓ | Size (MB) ↓ |
|-------|-------|--------|------|------------------|-------------|
| Random Forest | 0.45 | 0.62 | 0.91 | 2.1 | 1.2 |
| CNN | 0.28 | 0.38 | 0.96 | 45.0 | 12.5 |
| Hybrid | 0.25 | 0.35 | 0.97 | 48.0 | 14.0 |

### 6. Thesis Reporting

Include in research paper:
1. Dataset description (N samples, pH range, indicator type)
2. Preprocessing pipeline diagram
3. Model architectures
4. Comparison table (auto-generated)
5. Sample prediction screenshots with endpoint status
6. Limitations (lighting variance, device differences)

---

## Expected Outcomes (Hypothesis)

- **CNN** outperforms Random Forest on complex color gradients
- **Hybrid** may improve near endpoint where subtle color shifts matter
- **Random Forest** offers fastest inference for baseline comparison

---

## Reproducibility

Each training run stores:
- Model version ID
- Full hyperparameters (epochs, batch_size, learning_rate)
- Training history JSON
- TensorBoard logs path
- Timestamp and metrics

Activate best model via `/models` → Activate for production predictions.
