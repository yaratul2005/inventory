from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Inventory & Reseller Platform"
    app_env: str = "local"
    app_debug: bool = True

    database_url: str = "postgresql+psycopg2://inv_user:inv_password@localhost:5432/inv"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "amqp://inv_user:inv_password@localhost:5672//"
    celery_result_backend: str = "redis://localhost:6379/1"

    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


