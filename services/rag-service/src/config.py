from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    qdrant_url: str = "http://qdrant:6333"
    embedding_url: str = "http://embedding-service:8001"
    ollama_url: str = "http://ollama:11434"
    ollama_model: str = "qwen2.5:3b-instruct"
    qdrant_collection: str = "certifications"
    top_k: int = 5
    cors_allow_origins: str = "http://localhost:8080"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_allow_origins.split(",") if o.strip()]


def get_settings() -> Settings:
    return Settings()
