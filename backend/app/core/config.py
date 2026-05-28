from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "BigAPicker"
    environment: str = "development"
    database_url: str = "sqlite:///../data/bigapicker.sqlite3"
    backend_cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    llm_provider: str = "codex_oauth"
    codex_oauth_profile: str = "default"
    codex_oauth_token_path: str = "./data/auth/codex-oauth.json"
    codex_cli_path: str = "codex"
    codex_cli_timeout_seconds: int = 120
    codex_cli_sandbox: str = "read-only"
    gpt_model: str = "gpt-5.5"
    gpt_analysis_model: str = "gpt-5.5"
    gpt_review_model: str = "gpt-5.5"

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-5.5"
    enable_scheduler: bool = False
    allow_mock_data: bool = False
    hermes_ingest_token: str = ""
    app_password: str = ""

    model_config = SettingsConfigDict(env_file=(".env", "../.env"), env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
