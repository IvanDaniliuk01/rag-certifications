from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    qdrant_url: str = "http://qdrant:6333"
    embedding_url: str = "http://embedding-service:8001"
    qdrant_collection: str = "certifications"
    embed_dim: int = 384
    chunk_size: int = 500
    chunk_overlap: int = 80


def get_settings() -> Settings:
    return Settings()
