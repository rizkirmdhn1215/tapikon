import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prisma import Prisma

from app.core.config import get_settings
from app.api.routes import (
    dashboard,
    datasets,
    endpoint_config,
    evaluation,
    models,
    predictions,
    training,
)

logger = logging.getLogger(__name__)
settings = get_settings()
db = Prisma()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.model_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.tensorboard_dir).mkdir(parents=True, exist_ok=True)

    await db.connect()
    app.state.db = db
    logger.info("Database connected")
    yield
    await db.disconnect()
    logger.info("Database disconnected")


def create_app() -> FastAPI:
    app = FastAPI(
        title="pH Titration CNN API",
        description=(
            "REST API for pH estimation and titration endpoint detection "
            "using CNN and color feature regression models."
        ),
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
    app.include_router(datasets.router, prefix="/api/v1/datasets", tags=["Datasets"])
    app.include_router(predictions.router, prefix="/api/v1/predictions", tags=["Predictions"])
    app.include_router(training.router, prefix="/api/v1/training", tags=["Training"])
    app.include_router(models.router, prefix="/api/v1/models", tags=["Models"])
    app.include_router(evaluation.router, prefix="/api/v1/evaluation", tags=["Evaluation"])
    app.include_router(endpoint_config.router, prefix="/api/v1/endpoint-config", tags=["Endpoint Config"])

    @app.get("/health")
    async def health():
        return {"status": "healthy", "service": "pikon-backend"}

    return app


app = create_app()
