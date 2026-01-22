from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    # App
    app_name: str = Field(default="ai-observability-service")
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)

    # Database
    database_url: str = Field(alias="DATABASE_URL")

    # Provider selection
    ai_provider: str = Field(default="stub", alias="AI_PROVIDER")  # "openai" | "stub"

    # OpenAI
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="https://api.openai.com/v1", alias="OPENAI_BASE_URL")

    # Alerting
    slack_webhook_url: str | None = Field(default=None, alias="SLACK_WEBHOOK_URL")
    error_rate_threshold: float = Field(default=0.2, alias="ERROR_RATE_THRESHOLD")
    avg_latency_ms_threshold: int = Field(default=2000, alias="AVG_LATENCY_MS_THRESHOLD")
    cost_per_day_threshold_usd: float = Field(default=100.0, alias="COST_PER_DAY_THRESHOLD_USD")
    alerts_cooldown_seconds: int = Field(default=900, alias="ALERTS_COOLDOWN_SECONDS")
    min_requests_for_alert: int = Field(default=20, alias="MIN_REQUESTS_FOR_ALERT")


settings = Settings()  # type: ignore[call-arg]


