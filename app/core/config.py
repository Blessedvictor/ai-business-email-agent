from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "AI Business Email Agent"

    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str = (
        "sqlite:///./data/business_email_agent.db"
    )

    API_PREFIX: str = "/api/v1"

    DEBUG: bool = True

    # AI configuration
    USE_LLM_ANALYSIS: bool = False
    LLM_MODEL: str = "openai:gpt-4o-mini"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
