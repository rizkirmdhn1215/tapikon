from typing import Any, Optional

from prisma import Prisma
from prisma.models import TrainingHistory, ModelVersion


class TrainingRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def create(self, data: dict[str, Any]) -> TrainingHistory:
        return await self.db.traininghistory.create(data=data)

    async def get_by_id(self, training_id: str) -> Optional[TrainingHistory]:
        return await self.db.traininghistory.find_unique(where={"id": training_id})

    async def update(self, training_id: str, data: dict[str, Any]) -> TrainingHistory:
        return await self.db.traininghistory.update(
            where={"id": training_id}, data=data
        )

    async def list(self, skip: int = 0, take: int = 20) -> tuple[list[TrainingHistory], int]:
        items = await self.db.traininghistory.find_many(
            skip=skip,
            take=take,
            order={"createdAt": "desc"},
        )
        total = await self.db.traininghistory.count()
        return items, total

    async def get_latest(self) -> Optional[TrainingHistory]:
        return await self.db.traininghistory.find_first(
            order={"createdAt": "desc"},
        )

    async def get_running(self) -> Optional[TrainingHistory]:
        return await self.db.traininghistory.find_first(
            where={"status": "RUNNING"},
        )


class ModelVersionRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def create(self, data: dict[str, Any]) -> ModelVersion:
        return await self.db.modelversion.create(data=data)

    async def get_by_id(self, version_id: str) -> Optional[ModelVersion]:
        return await self.db.modelversion.find_unique(where={"id": version_id})

    async def get_active(self, model_type: str) -> Optional[ModelVersion]:
        return await self.db.modelversion.find_first(
            where={"modelType": model_type, "isActive": True},
            order={"createdAt": "desc"},
        )

    async def list(self) -> list[ModelVersion]:
        return await self.db.modelversion.find_many(order={"createdAt": "desc"})

    async def count(self) -> int:
        return await self.db.modelversion.count()

    async def set_active(self, version_id: str, model_type: str) -> ModelVersion:
        await self.db.modelversion.update_many(
            where={"modelType": model_type},
            data={"isActive": False},
        )
        return await self.db.modelversion.update(
            where={"id": version_id},
            data={"isActive": True},
        )

    async def get_best_r2(self) -> Optional[ModelVersion]:
        return await self.db.modelversion.find_first(
            where={"r2Score": {"not": None}},
            order={"r2Score": "desc"},
        )
