# Dataset Schema

## Metadata Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | UUID | Auto | Primary key |
| `image_path` | string | Yes | Original uploaded image path |
| `solution_name` | string | Yes | e.g. "HCl + NaOH 0.1M" |
| `indicator_type` | string | Yes | e.g. "Phenolphthalein", "Methyl Orange" |
| `actual_ph` | float (0–14) | No* | Ground truth pH for training |
| `lighting_condition` | string | No | e.g. "Natural", "Fluorescent", "LED" |
| `camera_angle` | string | No | e.g. "Top", "45°", "Side" |
| `distance_cm` | float | No | Camera-to-sample distance |
| `timestamp` | datetime | Auto | `created_at` field |

\*Required for training; optional for inference-only uploads.

---

## Extracted Color Features (Auto-computed)

Stored as JSON arrays after preprocessing:

| Feature | Dimensions | Description |
|---------|------------|-------------|
| `rgb_mean` | [R, G, B] | Mean RGB in cropped liquid region |
| `rgb_std` | [R, G, B] | Standard deviation RGB |
| `hsv_mean` | [H, S, V] | Mean HSV |
| `hsv_std` | [H, S, V] | Standard deviation HSV |
| `lab_mean` | [L, a, b] | Mean CIELAB |
| `lab_std` | [L, a, b] | Standard deviation CIELAB |

**Total feature vector:** 18 dimensions (used by Random Forest and Hybrid models).

---

## Example JSON Record

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "image_path": "/uploads/datasets/abc123.jpg",
  "solution_name": "HCl + NaOH 0.1M",
  "indicator_type": "Phenolphthalein",
  "actual_ph": 7.02,
  "lighting_condition": "Natural",
  "camera_angle": "Top",
  "distance_cm": 15.0,
  "rgb_mean": [145.2, 98.7, 132.1],
  "rgb_std": [12.3, 8.5, 10.2],
  "hsv_mean": [320.5, 45.2, 145.2],
  "hsv_std": [15.1, 10.3, 12.3],
  "lab_mean": [52.1, 25.3, -8.7],
  "lab_std": [5.2, 3.1, 4.5],
  "cropped_image_path": "/uploads/datasets/processed/abc123_cropped.jpg",
  "created_at": "2025-06-14T10:30:00Z"
}
```

---

## CSV Export Format

```csv
id,image_path,solution_name,indicator_type,actual_ph,lighting_condition,camera_angle,distance_cm,created_at
```

---

## Data Collection Guidelines (SMA Negeri 5 Payakumbuh)

1. **Consistency:** Use same smartphone model when possible
2. **Distance:** Maintain 10–20 cm from sample
3. **Lighting:** Document lighting condition for each batch
4. **pH Range:** Collect samples across full titration range (pH 3–11)
5. **Endpoint Focus:** Oversample near equivalence point (pH 6–8)
6. **Minimum Dataset:** ≥50 labeled images per indicator type for reliable CNN training

---

## Preprocessing Pipeline Reference

```
Upload → Resize context → White Balance (Gray-World) → Brightness Normalization
      → Liquid Region Detection (HSV saturation) → Crop → 224×224 Resize
      → Color Feature Extraction → Store
```
