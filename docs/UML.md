# UML Diagrams

## Use Case Diagram

```mermaid
graph TB
    Student([Siswa/Laboran])
    Researcher([Peneliti])
    Admin([Admin])

    subgraph System["Sistem PIKON"]
        UC1[Upload Dataset]
        UC2[Prediksi pH]
        UC3[Deteksi Endpoint]
        UC4[Training Model]
        UC5[Evaluasi Model]
        UC6[Kelola Konfigurasi]
        UC7[Export Dataset]
        UC8[Dashboard Monitoring]
    end

    Student --> UC2
    Student --> UC3
    Researcher --> UC1
    Researcher --> UC4
    Researcher --> UC5
    Researcher --> UC7
    Admin --> UC6
    Admin --> UC8
    Researcher --> UC8
```

---

## Class Diagram — Domain Layer

```mermaid
classDiagram
    class Dataset {
        +UUID id
        +String imagePath
        +String solutionName
        +String indicatorType
        +Float actualPh
        +JSON colorFeatures
        +DateTime createdAt
    }

    class Prediction {
        +UUID id
        +Float predictedPh
        +Float confidence
        +EndpointStatus endpointStatus
        +String modelVersionId
    }

    class ModelVersion {
        +UUID id
        +String version
        +ModelType modelType
        +Float mae
        +Float rmse
        +Float r2Score
        +Boolean isActive
    }

    class TrainingHistory {
        +UUID id
        +ModelType modelType
        +TrainingStatus status
        +JSON historyJson
    }

    class EndpointConfig {
        +Float endpointPhMin
        +Float endpointPhMax
        +Float overTitratedPh
    }

    Prediction --> ModelVersion
    TrainingHistory --> ModelVersion
    Dataset --> User
    Prediction --> User
```

---

## Sequence Diagram — Prediction Flow

```mermaid
sequenceDiagram
    actor User
    participant FE as Next.js Frontend
    participant API as FastAPI
    participant PP as Preprocessing Pipeline
    participant ML as Inference Service
    participant ED as Endpoint Detector
    participant DB as PostgreSQL

    User->>FE: Capture/Upload Image
    FE->>API: POST /predictions/predict
    API->>PP: preprocess_pipeline()
    PP->>PP: white balance, normalize, crop
    PP->>PP: extract_color_features()
    API->>ML: predict(image, features)
    ML->>ML: Load active CNN/RF/Hybrid model
    ML-->>API: predicted_ph
    API->>ED: detect(predicted_ph)
    ED-->>API: endpoint_status, confidence
    API->>DB: Save prediction record
    API-->>FE: PredictionResponse
    FE-->>User: Display pH & endpoint status
```

---

## Component Diagram

```mermaid
graph TB
    subgraph Frontend
        UI[Next.js 15 + Shadcn UI]
        RQ[React Query]
    end

    subgraph Backend
        Routes[API Routes]
        Services[Service Layer]
        Repos[Repository Layer]
        ML[ML Pipeline]
    end

    subgraph MLModule
        CV[OpenCV Preprocessing]
        RF[Random Forest]
        CNN[CNN Regressor]
        HY[Hybrid Model]
        EP[Endpoint Detector]
    end

    subgraph Data
        PG[(PostgreSQL)]
        FS[File Storage]
    end

    UI --> RQ --> Routes
    Routes --> Services --> Repos --> PG
    Services --> ML
    ML --> CV --> RF
    ML --> CV --> CNN
    ML --> CV --> HY
    ML --> EP
    Repos --> FS
```

---

## Activity Diagram — Training Pipeline

```mermaid
flowchart TD
    A[Start Training] --> B{Dataset ≥ 5 samples?}
    B -->|No| C[Error: Insufficient data]
    B -->|Yes| D[Load labeled datasets]
    D --> E[Preprocess all images]
    E --> F{Model Type?}
    F -->|RF| G[Train Random Forest on color features]
    F -->|CNN| H[Train CNN with TensorBoard]
    F -->|Hybrid| I[Train CNN then Hybrid regressor]
    G --> J[Evaluate MAE/RMSE/R²]
    H --> J
    I --> J
    J --> K[Save model version]
    K --> L[Set as active model]
    L --> M[Update training history]
    M --> N[Complete]
```

---

## Database ER Diagram

```mermaid
erDiagram
    users ||--o{ datasets : uploads
    users ||--o{ predictions : creates
    users ||--o{ training_history : starts
    model_versions ||--o{ predictions : used_in
    model_versions ||--o{ training_history : produces

    users {
        uuid id PK
        string email
        string role
    }

    datasets {
        uuid id PK
        string image_path
        float actual_ph
        json rgb_mean
    }

    predictions {
        uuid id PK
        float predicted_ph
        float confidence
        enum endpoint_status
    }

    model_versions {
        uuid id PK
        string version
        enum model_type
        float r2_score
        boolean is_active
    }

    training_history {
        uuid id PK
        enum status
        json history_json
    }

    endpoint_configs {
        uuid id PK
        float endpoint_ph_min
        float endpoint_ph_max
    }
```
