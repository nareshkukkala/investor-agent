# backend/config.py
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    database_url: str
    test_database_url: str = ""
    anthropic_api_key: str
    google_client_id: str
    google_client_secret: str
    jwt_secret: str
    frontend_url: str = "http://localhost:5173"
    backend_url: str = "http://localhost:8000"
    cookie_secure: bool = False
    skills_dir: str = "../skills"
    fred_api_key: str = ""

    model_config = {"env_file": ".env"}

settings = Settings()

SKILLS_PATH = Path(__file__).parent / settings.skills_dir
if not SKILLS_PATH.exists():
    raise ValueError(f"SKILLS_PATH does not exist: {SKILLS_PATH}. Check SKILLS_DIR in .env")
