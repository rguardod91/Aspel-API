import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

# Localización de infraestructura
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=True)

class Settings(BaseSettings):
    # Metadatos de la API (El campo que faltaba)
    PROJECT_NAME: str = "Aspel Web API"
    VERSION: str = "1.0.0"  # <--- Definición necesaria para main.py
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "Dev"

    # Infraestructura Crítica
    DATABASE_URL: str = Field(..., env="DATABASE_URL")
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    
    # Seguridad y Algoritmos
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_SECONDS: int = 30

    model_config = SettingsConfigDict(
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()