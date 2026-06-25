import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "TalentLens AI"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "super_secret_jwt_key_for_talentlens_ai_2026_enterprise_production_ready")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 Days
    
    # DB URI fallback to sqlite for easy local testing, using Postgres in Docker/Production
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "sqlite:///./talentlens.db"
    )
    
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    class Config:
        case_sensitive = True

settings = Settings()
