from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI-Powered Microservice Engine"
    API_V1_STR: str = "/api/v1"
    # Core Secrets
    GROQ_API_KEY: str
    DATABASE_URL: str = "sqlite+aiosqlite:///./tasks.db"

    # Engine Settings
    DEFAULT_LLM_MODEL: str = "groq/compound-mini"
    # Pydantic Configuration
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore"
    )


settings = Settings()