from pydantic_settings import BaseSettings
from typing import List, Optional
from pydantic import Field, model_validator
import os

class Settings(BaseSettings):
    # Database - reads from DATABASE_URL environment variable
    database_url: str = "postgresql://postgres:password@localhost:5432/ecommerce"
    
    # JWT
    secret_key: str = "your-super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    environment: str = "development"
    
    # CORS origins as a comma-separated string from .env
    cors_origins: str = "http://localhost:3000,http://localhost:5030"
    
    # Cloudinary — product image storage
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""
    
    # Razorpay — payment processing
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def allowed_origins(self) -> List[str]:
        """Parse CORS origins from comma-separated string"""
        origins = [o.strip() for o in self.cors_origins.split(",") if o.strip()]
        # Always include defaults
        defaults = [
            "http://localhost:3000",
            "http://localhost:5030",
            "http://localhost:52735",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:5030",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
        ]
        return list(set(origins + defaults))


# Create settings instance
settings = Settings()

# Database configuration
DATABASE_CONFIG = {
    "url": settings.database_url,
    "echo": settings.debug,
}

# JWT configuration
JWT_CONFIG = {
    "secret_key": settings.secret_key,
    "algorithm": settings.algorithm,
    "access_token_expire_minutes": settings.access_token_expire_minutes,
}
