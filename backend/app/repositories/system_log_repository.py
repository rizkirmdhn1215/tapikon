from typing import Any, Optional

from prisma import Prisma


class SystemLogRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def create(self, level: str, module: str, message: str, details: Optional[dict] = None):
        return await self.db.systemlog.create(
            data={
                "level": level,
                "module": module,
                "message": message,
                "details": details or {},
            }
        )


class EndpointConfigRepository:
    def __init__(self, db: Prisma):
        self.db = db

    async def get_active(self):
        return await self.db.endpointconfig.find_first(where={"isActive": True})

    async def update(self, config_id: str, data: dict[str, Any]):
        return await self.db.endpointconfig.update(where={"id": config_id}, data=data)
