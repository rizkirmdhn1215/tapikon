export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type ModelType = "RANDOM_FOREST" | "CNN" | "HYBRID";

export interface DashboardStats {
  total_dataset: number;
  total_predictions: number;
  total_models: number;
  best_accuracy: number | null;
  latest_training: TrainingHistory | null;
}

export interface Dataset {
  id: string;
  image_path: string;
  solution_name: string;
  indicator_type: string;
  actual_ph: number | null;
  lighting_condition: string | null;
  camera_angle: string | null;
  distance_cm: number | null;
  created_at: string;
  updated_at: string;
}

export interface Prediction {
  id: string;
  predicted_ph: number;
  confidence: number;
  endpoint_status: string;
  model_version: string;
  model_type: ModelType;
  inference_time_ms?: number;
  created_at?: string;
}

export interface TrainingHistory {
  id: string;
  model_type: ModelType;
  status: string;
  epochs: number;
  batch_size: number;
  mae: number | null;
  rmse: number | null;
  r2_score: number | null;
  started_at: string | null;
  completed_at: string | null;
  error_message: string | null;
}

export interface ModelVersion {
  id: string;
  version: string;
  model_type: ModelType;
  mae: number | null;
  rmse: number | null;
  r2_score: number | null;
  inference_ms: number | null;
  model_size_mb: number | null;
  is_active: boolean;
}

export interface EvaluationMetric {
  model_type: ModelType;
  model_version: string;
  mae: number;
  rmse: number;
  r2_score: number;
  inference_time_ms: number;
  model_size_mb: number;
}

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, options);
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "API request failed");
  }
  return res.json();
}

export const api = {
  dashboard: {
    stats: () => fetchApi<DashboardStats>("/api/v1/dashboard/stats"),
  },
  datasets: {
    list: (page = 1) => fetchApi<{ items: Dataset[]; total: number }>(`/api/v1/datasets?page=${page}`),
    upload: (formData: FormData) =>
      fetchApi<Dataset>("/api/v1/datasets/upload", { method: "POST", body: formData }),
    delete: (id: string) => fetchApi(`/api/v1/datasets/${id}`, { method: "DELETE" }),
    export: () => `${API_URL}/api/v1/datasets/export/csv`,
  },
  predictions: {
    list: (page = 1) =>
      fetchApi<{ items: Prediction[]; total: number }>(`/api/v1/predictions?page=${page}`),
    predict: (formData: FormData) =>
      fetchApi<Prediction>("/api/v1/predictions/predict", { method: "POST", body: formData }),
  },
  training: {
    start: (body: { model_type: ModelType; epochs: number; batch_size: number; learning_rate: number }) =>
      fetchApi<{ training_id: string }>("/api/v1/training/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
    stop: (id: string) => fetchApi(`/api/v1/training/${id}/stop`, { method: "POST" }),
    history: () => fetchApi<{ items: TrainingHistory[] }>("/api/v1/training/history"),
  },
  models: {
    list: () => fetchApi<ModelVersion[]>("/api/v1/models"),
    activate: (id: string) => fetchApi(`/api/v1/models/${id}/activate`, { method: "POST" }),
  },
  evaluation: {
    compare: () => fetchApi<{ metrics: EvaluationMetric[]; best_model: string | null }>("/api/v1/evaluation/compare"),
  },
  endpointConfig: {
    get: () => fetchApi<Record<string, number>>("/api/v1/endpoint-config"),
    update: (body: Record<string, number>) =>
      fetchApi("/api/v1/endpoint-config", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }),
  },
};
