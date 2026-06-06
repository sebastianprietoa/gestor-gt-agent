"""Configuración central del proyecto Gestor GT."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_OPENAI_MODEL = "gpt-5.5"
DEFAULT_NOTION_VERSION = "2022-06-28"


@dataclass(frozen=True)
class Settings:
    """Agrupa la configuración cargada desde el entorno."""

    openai_api_key: str | None
    openai_model: str
    notion_token: str | None
    notion_database_id: str | None
    notion_version: str
    teams_webhook_url: str | None
    env_exists: bool


def _load_env_file(path: Path = Path(".env")) -> None:
    """Carga un archivo .env simple sin depender de librerías externas."""

    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def load_settings() -> Settings:
    """Carga variables de entorno y valida lo necesario para el flujo."""

    env_exists = Path(".env").exists()
    _load_env_file()

    openai_api_key = os.getenv("OPENAI_API_KEY") or None
    openai_model = os.getenv("OPENAI_MODEL") or DEFAULT_OPENAI_MODEL
    notion_token = os.getenv("NOTION_TOKEN") or None
    notion_database_id = os.getenv("NOTION_DATABASE_ID") or None
    notion_version = os.getenv("NOTION_VERSION") or DEFAULT_NOTION_VERSION
    teams_webhook_url = os.getenv("TEAMS_WEBHOOK_URL") or None

    return Settings(
        openai_api_key=openai_api_key,
        openai_model=openai_model,
        notion_token=notion_token,
        notion_database_id=notion_database_id,
        notion_version=notion_version,
        teams_webhook_url=teams_webhook_url,
        env_exists=env_exists,
    )


def validate_notion_settings(settings: Settings) -> list[str]:
    """Devuelve errores claros si faltan valores obligatorios de Notion."""

    errors: list[str] = []
    if not settings.notion_token:
        errors.append("Falta NOTION_TOKEN en el archivo .env.")
    if not settings.notion_database_id:
        errors.append("Falta NOTION_DATABASE_ID en el archivo .env.")
    return errors


def validate_prompt_exists() -> bool:
    """Valida si el prompt del agente existe."""

    return Path("prompts/gestor_gt_system_prompt.md").exists()


def can_create_output_dir(output_path: str) -> bool:
    """Verifica que la carpeta de salida pueda crearse."""

    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        return True
    except OSError:
        return False


def get_openai_status(settings: Settings) -> str:
    """Resume el estado de OpenAI sin exponer secretos."""

    if not settings.openai_api_key:
        return "OPENAI_API_KEY no configurada. Se usará reporte básico."
    return f"OPENAI configurado correctamente con el modelo {settings.openai_model}."
