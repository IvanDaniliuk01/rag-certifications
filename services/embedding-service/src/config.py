from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    embedding_model: str = "intfloat/multilingual-e5-small"


def get_settings() -> Settings:
    return Settings()
