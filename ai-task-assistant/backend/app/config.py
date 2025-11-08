from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # App Settings
    app_name: str = "AI Task Assistant"
    debug: bool = True
    
    # Database Settings (will be used later)
    database_url: Optional[str] = None
    
    # AI Settings
    openai_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    default_model: str = "gpt-3.5-turbo"
    
    # Vector Store Settings
    chroma_persist_directory: str = "./chroma_db"
    
    # Security Settings
    secret_key: str = "your-secret-key-change-this-in-production"
    
    # CORS Settings
    allowed_origins: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Create global settings instance
settings = Settings()