from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "QClonAudit"
    app_version: str = "0.4.0"
    host_bind: str = "0.0.0.0"
    port: int = 8000
    redis_url: str = "redis://127.0.0.1:6379/0"
    gpu_endpoint: str = ""
    ibm_token: str = ""
    ibm_budget_seconds: int = 180
    qber_alarm_threshold: float = 0.11
    cors_origins: str = "*"


settings = Settings()
