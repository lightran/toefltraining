from functools import lru_cache
import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "TOEFL Sentence Trainer API"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./data/toefl_sentence_trainer.db"
    frontend_origin: str = "http://localhost:5173"
    exercise_time_limit_seconds: int = 45

    model_config = SettingsConfigDict(env_prefix="TOEFL_", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.database_url.startswith("sqlite:///"):
        db_path = settings.database_url.replace("sqlite:///", "", 1)
        directory = os.path.dirname(db_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
    return settings
