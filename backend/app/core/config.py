from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    app_name: str = "Contextly API"

    app_version: str = "1.0.0"

    api_prefix: str = "/api/v1"

    debug: bool = False

    max_history_messages: int = 10

    database_url: str

    jwt_secret_key: str

    jwt_algorithm: str = "HS256"

    access_token_expire_minutes: int = 30

    refresh_token_expire_days: int = 7

    max_upload_size_mb: int = 20

    storage_dir: Path = BASE_DIR / "storage"

    embedding_model: str = "gemini-embedding-001"

    chroma_dir: Path = BASE_DIR / "chroma_db"

    chroma_collection: str = "contextly_user_documents"

    chunk_size: int = 1000

    chunk_overlap: int = 200

    llm_model: str = "gemini-2.5-flash"

    top_k: int = 4

    demo_collection: str = "contextly_documents"

    demo_enabled: bool = True

    demo_data_dir: Path = BASE_DIR / "data"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
