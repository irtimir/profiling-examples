from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://demo:demo@postgres:5432/demo"
    redis_url: str = "redis://redis:6379/0"
    supplier_url: str = "http://external_api:8001"

    seed_on_startup: bool = True
    seed_products: int = 50_000
    seed_categories: int = 200
    seed_tags: int = 80

    otel_exporter_otlp_endpoint: str | None = None
    otel_service_name: str = "shop-app"


settings = Settings()
