"""Application settings loaded from environment variables (prefix RM_) or backend/.env."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_prefix="RM_", extra="ignore")

    app_name: str = "RakshaMitra Edge"
    version: str = "0.1.0"
    owner: str = "HAFSA SHAIK"

    database_url: str = f"sqlite:///{(BASE_DIR / 'data' / 'rakshamitra.db').as_posix()}"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    log_level: str = "INFO"
    history_retention_days: int = 0

    max_text_chars: int = 10_000
    max_image_mb: int = 8
    max_audio_mb: int = 25
    max_image_pixels: int = 40_000_000

    ai_provider: str = "mock"  # mock | transformers | qualcomm
    local_llm_model: str = "Qwen/Qwen3-4B-Instruct-2507"
    local_files_only: bool = True
    ocr_langs: str = "eng"
    stt_backend: str = "auto"  # auto | faster-whisper | transformers | none
    whisper_model: str = "openai/whisper-small"
    # Qualcomm provider: client for the GenieX local OpenAI-compatible server (loopback only).
    qualcomm_geniex_url: str = "http://127.0.0.1:18181/v1"
    qualcomm_model: str = "ai-hub-models/Qwen3-4B-Instruct-2507"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
