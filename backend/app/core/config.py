from pydantic_settings import BaseSettings
from pathlib import Path
import os

# Calculate absolute paths
# backend/app/core/config.py -> backend/app/core -> backend/app -> backend
BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BACKEND_ROOT.parent
DATABASE_DIR = BACKEND_ROOT / "data"
CONFIG_FILE = DATABASE_DIR / "config.json"
DATABASE_URL = f"sqlite:///{DATABASE_DIR / 'database.db'}"

class Settings(BaseSettings):
    """应用配置"""
    app_name: str = "食品产品经理助手"
    debug: bool = True
    database_url: str = str(DATABASE_URL)
    config_file_path: str = str(CONFIG_FILE)
    
    class Config:
        env_file = str(PROJECT_ROOT / ".env")
        extra = "ignore"

settings = Settings()
