from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Project Information
    PROJECT_NAME: str = "AI Career Intelligence Agent"
    API_VERSION: str = "1.0.0"

    # Database Configuration
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/ai_career_db"

    # AI Model Configuration
    GROQ_API_KEY: str = ""
    GEMINI_API_KEY: str = ""

    # JWT Authentication Configuration
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Environment Configuration
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Pydantic Settings Configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


# Global Settings Object
settings = Settings()