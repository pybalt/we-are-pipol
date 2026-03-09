from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./app/data/app.db"
    csv_path: str = "app/data/Data_example_-_Python_Coding_Challenge_-_GraphQL.csv"
    jwt_secret: str = "change-me-in-production"
    jwt_secret_old: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expire_seconds: int = 3600
    jwt_refresh_expire_seconds: int = 604800
    oauth_client_id: str = "pipol-client"
    oauth_client_secret: str = "pipol-secret"
    oauth_client_secret_old: str = ""
    oauth_allowed_scopes: str = "data:read data:write"
    redis_url: str = "redis://localhost:6379/0"
    gemini_api_key: str = ""

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
