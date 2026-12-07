from pathlib import Path
from pydantic_settings import BaseSettings

ROOT_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    app_name: str = "knowledge-extraction-engine"
    documents_dir: Path = ROOT_DIR / "data" / "documents"
    mongodb_uri: str = "mongodb://localhost:27017/"
    mongodb_database: str = "my_knowledge"