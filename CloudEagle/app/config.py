
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):

    GOOGLE_API_KEY: str
    MODEL_NAME: str = "gemini-2.0-flash"
    LOG_LEVEL: str = "INFO"
    REST_COUNTRIES_BASE_URL: str = "https://restcountries.com/v3.1"
    HTTP_TIMEOUT: int = 10
    HTTP_MAX_RETRIES: int = 2

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
