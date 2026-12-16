from pathlib import Path
from typing import Optional

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    APP_NAME: str
    APP_VERSION: str
    FILE_ALLOWED_TYPES: list
    FILE_MAX_SIZE: int
    FILE_DEFAULT_CHUNK_SIZE: int

    MONGODB_URL: str
    MONGODB_DATABASE: str

    GENERATION_BACKEND: str
    EMBEDDING_BACKEND: str

    OPENAI_API_KEY: str = ""
    OPENAI_API_URL: str = ""
    COHERE_API_KEY: str = ""

    GENERATION_MODEL_ID: Optional[str] = None
    EMBEDDING_MODEL_ID: Optional[str] = None
    EMBEDDING_MODEL_SIZE: Optional[int] = None
    INPUT_DEFAULT_MAX_CHARACTERS: int = Field(
        default=1024,
        validation_alias=AliasChoices(
            "INPUT_DEFAULT_MAX_CHARACTERS",
            "INPUT_DAFAULT_MAX_CHARACTERS",
        ),
    )
    GENERATION_DEFAULT_MAX_TOKENS: int = Field(
        default=200,
        validation_alias=AliasChoices(
            "GENERATION_DEFAULT_MAX_TOKENS",
            "GENERATION_DAFAULT_MAX_TOKENS",
        ),
    )
    GENERATION_DEFAULT_TEMPERATURE: float = Field(
        default=0.1,
        validation_alias=AliasChoices(
            "GENERATION_DEFAULT_TEMPERATURE",
            "GENERATION_DAFAULT_TEMPERATURE",
        ),
    )

    VECTOR_DB_BACKEND: str = "QDRANT"
    VECTOR_DB_PATH: str = "qdrant_db"
    VECTOR_DB_DISTANCE_METHOD: str = "cosine"

    PRIMARY_LANG: str = "en"
    DEFAULT_LANG: str = "en"

    class Config:
        env_file = Path(__file__).resolve().parents[1] / ".env"


def get_settings():
    return Settings()
