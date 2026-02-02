import os
from pydantic_settings import BaseSettings
from typing import Literal

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Podcast Creator with RAG"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # HuggingFace Models
    HUGGINGFACE_TOKEN: str = os.getenv("HUGGINGFACE_TOKEN", "")
    MINISTRAL_MODEL: str = os.getenv("MINISTRAL_MODEL", "mistralai/Ministral-3B-Reasoning")
    KUGELAUDIO_MODEL: str = os.getenv("KUGELAUDIO_MODEL", "kugelaudio/kugelaudio-0-open")
    
    # File handling
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "./outputs")
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    
    # Podcast generation
    MAX_INPUT_LENGTH: int = int(os.getenv("MAX_INPUT_LENGTH", "20000"))
    MAX_PODCAST_DURATION: int = int(os.getenv("MAX_PODCAST_DURATION", "600"))  # 10 minutes
    
    # Voice preferences
    VOICE_STYLES: list = ["female", "male"]
    SUMMARY_STYLES: list = [
        "academic",      # Tudományos megközelítés
        "casual",        # Közvetlen, barátságos hangnem
        "journalistic",  # Újságírói stílus
        "storytelling",  # Történetmesélő stílus
        "technical",     # Technikai, részletes
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
