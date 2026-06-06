from pathlib import Path

from src.config import (
    can_create_output_dir,
    load_settings,
    validate_notion_settings,
    validate_prompt_exists,
)


def test_validate_notion_settings_fails_when_missing_token(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("NOTION_TOKEN", raising=False)
    monkeypatch.setenv("NOTION_DATABASE_ID", "db-id")
    Path(".env").write_text("NOTION_DATABASE_ID=db-id\n", encoding="utf-8")
    settings = load_settings()
    errors = validate_notion_settings(settings)
    assert any("NOTION_TOKEN" in error for error in errors)


def test_load_settings_allows_missing_openai_key(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("NOTION_TOKEN", "token")
    monkeypatch.setenv("NOTION_DATABASE_ID", "db-id")
    Path(".env").write_text("NOTION_TOKEN=token\nNOTION_DATABASE_ID=db-id\n", encoding="utf-8")

    settings = load_settings()
    assert settings.openai_api_key is None
    assert settings.openai_model == "gpt-5.5"


def test_validate_prompt_and_output_dir(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    Path("prompts").mkdir()
    Path("prompts/gestor_gt_system_prompt.md").write_text("prompt", encoding="utf-8")
    assert validate_prompt_exists() is True
    assert can_create_output_dir("outputs/reporte_semanal.txt") is True

