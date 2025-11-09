import os

from loguru import logger
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))


class Settings(BaseSettings):
    LLM_HOST: str = "http://localhost:11434/v1"
    LLM_MODEL: str = "llama3.2"
    LLM_API_KEY: SecretStr = SecretStr("fake-api-key")

    TEMP_CLONE_DIR: str = os.path.join(BASE_DIR, "..", ".tmp_repos")

    LOG_FORMAT: str = "{time:YYYY-MM-DD at HH:mm:ss} | {level} | {message}"
    LOG_ROTATION: str = "10 MB"

    model_config = SettingsConfigDict(
        env_file=os.path.join(BASE_DIR, "..", ".env"), extra="ignore"
    )


settings = Settings()

log_file_path = os.path.join(BASE_DIR, "..", "log.txt")
logger.add(
    log_file_path,
    format=settings.LOG_FORMAT,
    level="INFO",
    rotation=settings.LOG_ROTATION,
)
