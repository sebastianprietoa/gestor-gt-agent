"""Utilidades para consultar y extraer datos desde Notion."""

from __future__ import annotations

import os
from typing import Any

import requests
from dotenv import load_dotenv


load_dotenv()


def get_env_var(name: str, required: bool = True) -> str | None:
    """Obtiene una variable de entorno y valida su presencia si es obligatoria."""

    value = os.getenv(name)
    if required and not value:
        raise ValueError(f"Falta la variable de entorno obligatoria: {name}")
    return value


def load_environment() -> None:
    """Carga variables desde el archivo .env."""

    load_dotenv()


def validate_notion_config() -> None:
    """Valida la configuración mínima necesaria para consultar Notion."""

    get_env_var("NOTION_TOKEN")
    get_env_var("NOTION_DATABASE_ID")


def _notion_headers() -> dict[str, str]:
    """Construye las cabeceras básicas para la API de Notion."""

    token = get_env_var("NOTION_TOKEN")
    version = get_env_var("NOTION_VERSION", required=False) or "2022-06-28"
    return {
        "Authorization": f"Bearer {token}",
        "Notion-Version": version,
        "Content-Type": "application/json",
    }


def query_notion_database() -> list[dict]:
    """Consulta la base de datos de Notion y devuelve proyectos normalizados."""

    validate_notion_config()
    database_id = get_env_var("NOTION_DATABASE_ID")
    url = f"https://api.notion.com/v1/databases/{database_id}/query"
    projects: list[dict] = []
    payload: dict[str, Any] = {}

    while True:
        response = requests.post(url, headers=_notion_headers(), json=payload, timeout=30)
        if not response.ok:
            raise RuntimeError(
                f"La API de Notion falló con estado {response.status_code}: {response.text}"
            )

        data = response.json()
        for page in data.get("results", []):
            projects.append(extract_project_from_page(page))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data.get("next_cursor")

    return projects


def _title_value(property_data: dict | None) -> str:
    """Lee el texto de una propiedad tipo título."""

    if not property_data:
        return ""
    parts = property_data.get("title", [])
    return "".join(part.get("plain_text", "") for part in parts).strip()


def _rich_text_value(property_data: dict | None) -> str:
    """Lee el texto de una propiedad rich text."""

    if not property_data:
        return ""
    parts = property_data.get("rich_text", [])
    return "".join(part.get("plain_text", "") for part in parts).strip()


def _select_value(property_data: dict | None) -> str:
    """Lee una propiedad de tipo select o status."""

    if not property_data:
        return ""
    value = property_data.get("select") or property_data.get("status")
    if not value:
        return ""
    return value.get("name", "").strip()


def _date_value(property_data: dict | None) -> str:
    """Lee una propiedad de fecha."""

    if not property_data:
        return ""
    value = property_data.get("date")
    if not value:
        return ""
    start = value.get("start", "")
    end = value.get("end")
    return f"{start} - {end}" if end else start


def _people_value(property_data: dict | None) -> str:
    """Lee una propiedad de personas."""

    if not property_data:
        return ""
    people = property_data.get("people", [])
    return ", ".join(person.get("name", "") for person in people if person.get("name")).strip()


def _url_value(property_data: dict | None) -> str:
    """Lee una propiedad de URL."""

    if not property_data:
        return ""
    return (property_data.get("url") or "").strip()


def _checkbox_value(property_data: dict | None) -> bool:
    """Lee una propiedad de tipo checkbox."""

    if not property_data:
        return False
    return bool(property_data.get("checkbox", False))


def extract_project_from_page(page: dict) -> dict:
    """Normaliza una página de Notion al formato interno de proyecto."""

    properties = page.get("properties", {})
    return {
        "cliente": _title_value(properties.get("Cliente")),
        "proyecto": _title_value(properties.get("Proyecto")),
        "tipo_proyecto": _select_value(properties.get("Tipo de proyecto")),
        "responsable": _people_value(properties.get("Responsable")),
        "estado_proyecto": _select_value(properties.get("Estado proyecto")),
        "fecha_entrega": _date_value(properties.get("Fecha entrega")),
        "riesgo": _select_value(properties.get("Riesgo")),
        "proximo_hito": _rich_text_value(properties.get("Próximo hito")),
        "fecha_proximo_hito": _date_value(properties.get("Fecha próximo hito")),
        "pendiente_cliente": _checkbox_value(properties.get("Pendiente cliente")),
        "pendiente_interno": _checkbox_value(properties.get("Pendiente interno")),
        "link_carpeta": _url_value(properties.get("Link carpeta OneDrive/Teams")),
        "ultima_actualizacion": _date_value(properties.get("Última actualización")),
        "url": page.get("url", ""),
    }
