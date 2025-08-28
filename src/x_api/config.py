from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "X API Connector"
    version: str = "0.1.0"
    debug: bool = False
    log_level: str = "INFO"
    
    # Only server-side secret
    mesh_bearer_secret: str
    
    # Optional system-level credentials (if needed)
    x_developer_app_id: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"


settings = Settings()