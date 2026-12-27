from enum import StrEnum
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    DEV = "dev"
    STAGING = "staging"
    PRODUCTION = "production"


class ScaleSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SCALE_",
        case_sensitive=False,
        extra="ignore",
    )
    app_name: str = "SCALE"
    environment: Environment = Environment.DEV
    debug: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
