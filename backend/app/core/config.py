from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """应用配置"""
    app_name: str = "食品产品经理助手"
    debug: bool = True
    database_url: str = "sqlite:///./data/database.db"
    config_file_path: str = "./data/config.json"
    
    class Config:
        env_file = ".env"

settings = Settings()
