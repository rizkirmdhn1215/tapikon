import csv
import io
import json
import uuid
from pathlib import Path
from typing import Optional

import aiofiles

from app.core.config import get_settings
from app.domain.schemas import DatasetCreate, DatasetUpdate, DatasetResponse, DatasetListResponse
from app.ml.color_features import extract_color_features
from app.ml.preprocessing import preprocess_pipeline
from app.repositories.dataset_repository import DatasetRepository

settings = get_settings()


class DatasetService:
    def __init__(self, db):
        self.repo = DatasetRepository(db)

    async def upload(
        self,
        file_content: bytes,
        filename: str,
        metadata: DatasetCreate,
    ) -> DatasetResponse:
        upload_dir = Path(settings.upload_dir) / "datasets"
        upload_dir.mkdir(parents=True, exist_ok=True)

        ext = Path(filename).suffix or ".jpg"
        unique_name = f"{uuid.uuid4().hex}{ext}"
        file_path = upload_dir / unique_name

        async with aiofiles.open(file_path, "wb") as f:
            await f.write(file_content)

        processed_dir = upload_dir / "processed"
        result = preprocess_pipeline(str(file_path), output_dir=processed_dir, save_cropped=True)
        features = extract_color_features(result.resized_image)

        record = await self.repo.create({
            "imagePath": str(file_path),
            "solutionName": metadata.solution_name,
            "indicatorType": metadata.indicator_type,
            "actualPh": metadata.actual_ph,
            "lightingCondition": metadata.lighting_condition,
            "cameraAngle": metadata.camera_angle,
            "distanceCm": metadata.distance_cm,
            "rgbMean": features.rgb_mean,
            "rgbStd": features.rgb_std,
            "hsvMean": features.hsv_mean,
            "hsvStd": features.hsv_std,
            "labMean": features.lab_mean,
            "labStd": features.lab_std,
            "croppedImagePath": str(processed_dir / f"{Path(file_path).stem}_cropped.jpg"),
        })

        return self._to_response(record)

    async def get(self, dataset_id: str) -> Optional[DatasetResponse]:
        record = await self.repo.get_by_id(dataset_id)
        return self._to_response(record) if record else None

    async def list(
        self,
        page: int = 1,
        page_size: int = 20,
        solution_name: Optional[str] = None,
    ) -> DatasetListResponse:
        skip = (page - 1) * page_size
        items, total = await self.repo.list(skip=skip, take=page_size, solution_name=solution_name)
        return DatasetListResponse(
            items=[self._to_response(i) for i in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def update(self, dataset_id: str, data: DatasetUpdate) -> Optional[DatasetResponse]:
        update_data = {}
        if data.solution_name is not None:
            update_data["solutionName"] = data.solution_name
        if data.indicator_type is not None:
            update_data["indicatorType"] = data.indicator_type
        if data.actual_ph is not None:
            update_data["actualPh"] = data.actual_ph
        if data.lighting_condition is not None:
            update_data["lightingCondition"] = data.lighting_condition
        if data.camera_angle is not None:
            update_data["cameraAngle"] = data.camera_angle
        if data.distance_cm is not None:
            update_data["distanceCm"] = data.distance_cm

        if not update_data:
            return await self.get(dataset_id)

        record = await self.repo.update(dataset_id, update_data)
        return self._to_response(record)

    async def delete(self, dataset_id: str) -> bool:
        record = await self.repo.get_by_id(dataset_id)
        if not record:
            return False
        for path in [record.imagePath, record.croppedImagePath]:
            if path and Path(path).exists():
                Path(path).unlink(missing_ok=True)
        await self.repo.delete(dataset_id)
        return True

    async def export_csv(self) -> str:
        datasets, _ = await self.repo.list(skip=0, take=10000)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "id", "image_path", "solution_name", "indicator_type", "actual_ph",
            "lighting_condition", "camera_angle", "distance_cm", "created_at",
        ])
        for ds in datasets:
            writer.writerow([
                ds.id, ds.imagePath, ds.solutionName, ds.indicatorType,
                ds.actualPh, ds.lightingCondition, ds.cameraAngle,
                ds.distanceCm, ds.createdAt.isoformat(),
            ])
        return output.getvalue()

    @staticmethod
    def _to_response(record) -> DatasetResponse:
        def parse_json(val):
            if val is None:
                return None
            if isinstance(val, str):
                return json.loads(val)
            return val

        return DatasetResponse(
            id=record.id,
            image_path=record.imagePath,
            solution_name=record.solutionName,
            indicator_type=record.indicatorType,
            actual_ph=record.actualPh,
            lighting_condition=record.lightingCondition,
            camera_angle=record.cameraAngle,
            distance_cm=record.distanceCm,
            rgb_mean=parse_json(record.rgbMean),
            rgb_std=parse_json(record.rgbStd),
            hsv_mean=parse_json(record.hsvMean),
            hsv_std=parse_json(record.hsvStd),
            lab_mean=parse_json(record.labMean),
            lab_std=parse_json(record.labStd),
            cropped_image_path=record.croppedImagePath,
            created_at=record.createdAt,
            updated_at=record.updatedAt,
        )
