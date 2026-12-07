from pathlib import Path
from app.config import ROOT_DIR, Settings

def test_settings_default_values():
    settings = Settings()

    assert settings.app_name == "knowledge-extraction-engine"
    assert settings.documents_dir == ROOT_DIR / "data" / "documents"

def test_settings_override(monkeypatch):
    temp_name = "a-different-name"
    temp_dir = "a_different_path"

    monkeypatch.setenv("APP_NAME", temp_name)
    monkeypatch.setenv("DOCUMENTS_DIR", temp_dir)

    temp_settings = Settings()

    assert temp_settings.app_name == temp_name
    assert temp_settings.documents_dir == Path(temp_dir)