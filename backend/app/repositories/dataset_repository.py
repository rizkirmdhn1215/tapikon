from typing import Any, Optional

from prisma import Prisma
from prisma.models import Dataset


class DatasetRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def create(self, data: dict[str, Any]) -> Dataset:
        return await self.db.dataset.create(data=data)

    async def get_by_id(self, dataset_id: str) -> Optional[Dataset]:
        return await self.db.dataset.find_unique(where={"id": dataset_id})

    async def list(
        self,
        skip: int = 0,
        take: int = 20,
        solution_name: Optional[str] = None,
    ) -> tuple[list[Dataset], int]:
        where: dict[str, Any] = {}
        if solution_name:
            where["solutionName"] = {"contains": solution_name, "mode": "insensitive"}

        items = await self.db.dataset.find_many(
            where=where,
            skip=skip,
            take=take,
            order={"createdAt": "desc"},
        )
        total = await self.db.dataset.count(where=where)
        return items, total

    async def update(self, dataset_id: str, data: dict[str, Any]) -> Dataset:
        return await self.db.dataset.update(where={"id": dataset_id}, data=data)

    async def delete(self, dataset_id: str) -> Dataset:
        return await self.db.dataset.delete(where={"id": dataset_id})

    async def get_all_with_labels(self) -> list[Dataset]:
        return await self.db.dataset.find_many(
            where={"actualPh": {"not": None}},
            order={"createdAt": "asc"},
        )

    async def count(self) -> int:
        return await self.db.dataset.count()
