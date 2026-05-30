from functools import lru_cache
import os

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError:
    class BaseSettings:
        def __init__(self, **values):
            for name in self.__annotations__:
                default = getattr(self, name)
                value = values.get(name, os.getenv(name.upper(), default))
                setattr(self, name, value)

    def SettingsConfigDict(**kwargs):
        return kwargs


class Settings(BaseSettings):
    app_name: str = "Local Multi-Agent Collaboration Platform"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/multi_agent_ai"
    jwt_secret: str = "change-me-in-production"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3"
    embedding_model: str = "all-MiniLM-L6-v2"
    vector_store_path: str = "./storage/faiss"
    upload_dir: str = "./storage/uploads"
    sqlite_path: str = "./storage/app.db"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
