import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from typing import Optional

# Load environment variables from .env file
def get_env_path():
    # Fallback to current directory
    env_path = Path(".env")
    if env_path.exists():
        return env_path
    return Path(__file__).parent.parent / ".env"

env_path = get_env_path()
load_dotenv(dotenv_path=env_path)

class Settings(BaseSettings):
    print("Loading configuration from .env file at:", env_path)
    model_config = {
        "env_file": str(env_path),
        "case_sensitive": False,
        "extra": "allow"
    }

    # Database Configuration
    database_url: str
    db_user: str
    db_password: str
    db_name: str
    db_host: str
    db_port: int

    # WhatsApp Configuration
    whatsapp_access_token: str
    whatsapp_phone_number_id: str
    whatsapp_business_account_id: str
    whatsapp_api_version: str
    whatsapp_api_base_url: str

    # Webhook Configuration
    webhook_verify_token: str
    webhook_url: Optional[str]

    # Redis Configuration
    redis_url: str

    # Application Configuration
    environment: str
    log_level: str
    session_timeout_hours: int
    max_retries: int

    # Server Configuration
    host: str
    port: int


settings = Settings()
