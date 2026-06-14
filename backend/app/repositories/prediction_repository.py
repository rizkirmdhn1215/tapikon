from typing import Any, Optional

from prisma import Prisma
from prisma.models import Prediction


class PredictionRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def create(self, data: dict[str, Any]) -> Prediction:
        return await self.db.prediction.create(data=data)

    async def get_by_id(self, prediction_id: str) -> Optional[Prediction]:
        return await self.db.prediction.find_unique(
            where={"id": prediction_id},
            include={"modelVersion": True},
        )

    async def list(self, skip: int = 0, take: int = 20) -> tuple[list[Prediction], int]:
        items = await self.db.prediction.find_many(
            skip=skip,
            take=take,
            order={"createdAt": "desc"},
            include={"modelVersion": True},
        )
        total = await self.db.prediction.count()
        return items, total

    async def count(self) -> int:
        return await self.db.prediction.count()
