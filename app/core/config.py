from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "PartnerSphere"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    secret_key: str = "dev-only-change-me"
    access_token_expire_minutes: int = 60
    database_url: str = "sqlite:///./partnersphere.db"
    redis_url: str = "redis://localhost:6379/0"
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic_bookings: str = "booking-events"
    outbox_poll_seconds: int = 2
    rate_limit_per_minute: int = 120
    commission_rate: float = 0.08
    cors_origins: str = "http://localhost:3000,http://localhost:8000"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    @property
    def cors_origin_list(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
