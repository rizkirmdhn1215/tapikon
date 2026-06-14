-- CreateEnum
CREATE TYPE "UserRole" AS ENUM ('ADMIN', 'RESEARCHER', 'STUDENT');

-- CreateEnum
CREATE TYPE "ModelType" AS ENUM ('RANDOM_FOREST', 'CNN', 'HYBRID');

-- CreateEnum
CREATE TYPE "TrainingStatus" AS ENUM ('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', 'STOPPED');

-- CreateEnum
CREATE TYPE "EndpointStatus" AS ENUM ('NOT_STARTED', 'APPROACHING_ENDPOINT', 'ENDPOINT_REACHED', 'OVER_TITRATED');

-- CreateTable
CREATE TABLE "users" (
    "id" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "password_hash" TEXT NOT NULL,
    "role" "UserRole" NOT NULL DEFAULT 'STUDENT',
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "users_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "datasets" (
    "id" TEXT NOT NULL,
    "image_path" TEXT NOT NULL,
    "solution_name" TEXT NOT NULL,
    "indicator_type" TEXT NOT NULL,
    "actual_ph" DOUBLE PRECISION,
    "lighting_condition" TEXT,
    "camera_angle" TEXT,
    "distance_cm" DOUBLE PRECISION,
    "rgb_mean" JSONB,
    "rgb_std" JSONB,
    "hsv_mean" JSONB,
    "hsv_std" JSONB,
    "lab_mean" JSONB,
    "lab_std" JSONB,
    "cropped_image_path" TEXT,
    "uploaded_by_id" TEXT,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "datasets_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "predictions" (
    "id" TEXT NOT NULL,
    "image_path" TEXT NOT NULL,
    "predicted_ph" DOUBLE PRECISION NOT NULL,
    "confidence" DOUBLE PRECISION NOT NULL,
    "endpoint_status" "EndpointStatus" NOT NULL,
    "model_version_id" TEXT NOT NULL,
    "model_type" "ModelType" NOT NULL,
    "inference_time_ms" DOUBLE PRECISION,
    "user_id" TEXT,
    "metadata" JSONB,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "predictions_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "training_history" (
    "id" TEXT NOT NULL,
    "model_type" "ModelType" NOT NULL,
    "status" "TrainingStatus" NOT NULL DEFAULT 'PENDING',
    "epochs" INTEGER NOT NULL DEFAULT 50,
    "batch_size" INTEGER NOT NULL DEFAULT 32,
    "learning_rate" DOUBLE PRECISION,
    "train_loss" DOUBLE PRECISION,
    "val_loss" DOUBLE PRECISION,
    "mae" DOUBLE PRECISION,
    "rmse" DOUBLE PRECISION,
    "r2_score" DOUBLE PRECISION,
    "history_json" JSONB,
    "tensorboard_path" TEXT,
    "model_version_id" TEXT,
    "started_by_id" TEXT,
    "started_at" TIMESTAMP(3),
    "completed_at" TIMESTAMP(3),
    "error_message" TEXT,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "training_history_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "model_versions" (
    "id" TEXT NOT NULL,
    "version" TEXT NOT NULL,
    "model_type" "ModelType" NOT NULL,
    "file_path" TEXT NOT NULL,
    "model_size_mb" DOUBLE PRECISION,
    "mae" DOUBLE PRECISION,
    "rmse" DOUBLE PRECISION,
    "r2_score" DOUBLE PRECISION,
    "inference_ms" DOUBLE PRECISION,
    "is_active" BOOLEAN NOT NULL DEFAULT false,
    "metadata" JSONB,
    "trained_at" TIMESTAMP(3),
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "model_versions_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "system_logs" (
    "id" TEXT NOT NULL,
    "level" TEXT NOT NULL,
    "module" TEXT NOT NULL,
    "message" TEXT NOT NULL,
    "details" JSONB,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT "system_logs_pkey" PRIMARY KEY ("id")
);

-- CreateTable
CREATE TABLE "endpoint_configs" (
    "id" TEXT NOT NULL,
    "name" TEXT NOT NULL,
    "endpoint_ph_min" DOUBLE PRECISION NOT NULL DEFAULT 6.8,
    "endpoint_ph_max" DOUBLE PRECISION NOT NULL DEFAULT 7.2,
    "approaching_ph_min" DOUBLE PRECISION NOT NULL DEFAULT 6.0,
    "approaching_ph_max" DOUBLE PRECISION NOT NULL DEFAULT 8.0,
    "over_titrated_ph" DOUBLE PRECISION NOT NULL DEFAULT 8.5,
    "under_titrated_ph" DOUBLE PRECISION NOT NULL DEFAULT 5.5,
    "is_active" BOOLEAN NOT NULL DEFAULT true,
    "created_at" TIMESTAMP(3) NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP(3) NOT NULL,

    CONSTRAINT "endpoint_configs_pkey" PRIMARY KEY ("id")
);

-- CreateIndex
CREATE UNIQUE INDEX "users_email_key" ON "users"("email");

-- CreateIndex
CREATE INDEX "datasets_solution_name_idx" ON "datasets"("solution_name");

-- CreateIndex
CREATE INDEX "datasets_indicator_type_idx" ON "datasets"("indicator_type");

-- CreateIndex
CREATE INDEX "datasets_actual_ph_idx" ON "datasets"("actual_ph");

-- CreateIndex
CREATE INDEX "predictions_created_at_idx" ON "predictions"("created_at");

-- CreateIndex
CREATE INDEX "training_history_status_idx" ON "training_history"("status");

-- CreateIndex
CREATE INDEX "training_history_model_type_idx" ON "training_history"("model_type");

-- CreateIndex
CREATE UNIQUE INDEX "model_versions_version_key" ON "model_versions"("version");

-- CreateIndex
CREATE INDEX "model_versions_model_type_idx" ON "model_versions"("model_type");

-- CreateIndex
CREATE INDEX "model_versions_is_active_idx" ON "model_versions"("is_active");

-- CreateIndex
CREATE INDEX "system_logs_level_idx" ON "system_logs"("level");

-- CreateIndex
CREATE INDEX "system_logs_created_at_idx" ON "system_logs"("created_at");

-- CreateIndex
CREATE UNIQUE INDEX "endpoint_configs_name_key" ON "endpoint_configs"("name");

-- AddForeignKey
ALTER TABLE "datasets" ADD CONSTRAINT "datasets_uploaded_by_id_fkey" FOREIGN KEY ("uploaded_by_id") REFERENCES "users"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "predictions" ADD CONSTRAINT "predictions_model_version_id_fkey" FOREIGN KEY ("model_version_id") REFERENCES "model_versions"("id") ON DELETE RESTRICT ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "predictions" ADD CONSTRAINT "predictions_user_id_fkey" FOREIGN KEY ("user_id") REFERENCES "users"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "training_history" ADD CONSTRAINT "training_history_model_version_id_fkey" FOREIGN KEY ("model_version_id") REFERENCES "model_versions"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- AddForeignKey
ALTER TABLE "training_history" ADD CONSTRAINT "training_history_started_by_id_fkey" FOREIGN KEY ("started_by_id") REFERENCES "users"("id") ON DELETE SET NULL ON UPDATE CASCADE;

-- Seed default endpoint configuration
INSERT INTO "endpoint_configs" ("id", "name", "endpoint_ph_min", "endpoint_ph_max", "approaching_ph_min", "approaching_ph_max", "over_titrated_ph", "under_titrated_ph", "is_active", "created_at", "updated_at")
VALUES (gen_random_uuid(), 'default', 6.8, 7.2, 6.0, 8.0, 8.5, 5.5, true, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT ("name") DO NOTHING;
