from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "postgresql://pikon:pikon_secret@localhost:5432/pikon_db"
    secret_key: str = "change-me-in-production"
    cors_origins: str = "http://localhost:3000"
    upload_dir: str = "./uploads"
    model_dir: str = "./models"
    tensorboard_dir: str = "./tensorboard"

    endpoint_ph_min: float = 6.8
    endpoint_ph_max: float = 7.2
    approaching_ph_min: float = 6.0
    approaching_ph_max: float = 8.0
    over_titrated_ph: float = 8.5
    under_titrated_ph: float = 5.5

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
