from typing import List, Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "PUP Registrar RRDMS API"
    environment: str = "development"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_exp_minutes: int = 60
    refresh_token_days: int = 7
    cors_origins: str = "http://localhost:3000"
    database_url: str = "sqlite:///./pup_rrdms.db"
    redis_url: str = "redis://localhost:6379/0"
    r2_endpoint: Optional[str] = None
    r2_access_key: Optional[str] = None
    r2_secret_key: Optional[str] = None
    r2_bucket: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_settings() -> "Settings":
    return Settings()


settings = get_settings()
