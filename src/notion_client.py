"""Cliente ligero para consultar y normalizar datos desde Notion."""

from __future__ import annotations

from typing import Any

import requests

from src.config import Settings, load_settings, validate_notion_settings
from src.models import Project
from src.risk import suggest_risk


def _property_data(page: dict, name: str) -> dict | None:
    """Obtiene una propiedad de Notion si existe."""

    properties = page.get("properties", {})
    value = properties.get(name)
    return value if isinstance(value, dict) else None


def _title_value(property_data: dict | None) -> str:
    """Lee el valor de una propiedad title."""

    if not property_data:
        return ""
    return "".join(part.get("plain_text", "") for part in property_data.get("title", [])).strip()


def _rich_text_value(property_data: dict | None) -> str:
    """Lee el valor de una propiedad rich_text."""

    if not property_data:
        return ""
    return "".join(part.get("plain_text", "") for part in property_data.get("rich_text", [])).strip()


def _select_like_value(property_data: dict | None) -> str:
    """Lee select, status, relation o multi_select de forma tolerante."""

    if not property_data:
        return ""

    for key in ("select", "status"):
        value = property_data.get(key)
        if isinstance(value, dict):
            name = value.get("name", "").strip()
            if name:
                return name

    relation = property_data.get("relation")
    if isinstance(relation, list) and relation:
        related_ids = [item.get("id", "") for item in relation if item.get("id")]
        return ", ".join(related_ids)

    multi_select = property_data.get("multi_select")
    if isinstance(multi_select, list) and multi_select:
        names = [item.get("name", "").strip() for item in multi_select if item.get("name")]
        return ", ".join(names)

    return ""


def _date_value(property_data: dict | None) -> str:
    """Lee una propiedad de fecha."""

    if not property_data:
        return ""
    value = property_data.get("date")
    if not isinstance(value, dict):
        return ""
    start = value.get("start", "") or ""
    end = value.get("end")
    return f"{start} - {end}" if end else start


def _people_value(property_data: dict | None) -> str:
    """Lee una propiedad de personas."""

    if not property_data:
        return ""
    people = property_data.get("people", [])
    if not isinstance(people, list):
        return ""
    return ", ".join(person.get("name", "") for person in people if person.get("name")).strip()


def _url_value(property_data: dict | None) -> str:
    """Lee una propiedad URL."""

    if not property_data:
        return ""
    return (property_data.get("url") or "").strip()


def _checkbox_value(property_data: dict | None) -> bool:
    """Lee una propiedad checkbox."""

    if not property_data:
        return False
    return bool(property_data.get("checkbox", False))


def extract_project_from_page(page: dict) -> dict:
    """Normaliza una página de Notion al formato interno del proyecto."""

    project = Project(
        cliente=_title_value(_property_data(page, "Cliente")),
        proyecto=_title_value(_property_data(page, "Proyecto")),
        tipo_proyecto=_select_like_value(_property_data(page, "Tipo de proyecto")),
        responsable=_people_value(_property_data(page, "Responsable")),
        estado=_select_like_value(_property_data(page, "Estado proyecto")),
        fecha_entrega=_date_value(_property_data(page, "Fecha entrega")),
        riesgo=_select_like_value(_property_data(page, "Riesgo")),
        proximo_hito=_rich_text_value(_property_data(page, "Próximo hito")),
        fecha_proximo_hito=_date_value(_property_data(page, "Fecha próximo hito")),
        pendiente_cliente=_checkbox_value(_property_data(page, "Pendiente cliente")),
        pendiente_interno=_checkbox_value(_property_data(page, "Pendiente interno")),
        link_carpeta=_url_value(_property_data(page, "Link carpeta OneDrive/Teams")),
        ultima_actualizacion=_date_value(_property_data(page, "Última actualización")),
        url=page.get("url", "") or "",
    )
    data = project.to_dict()
    data["estado_proyecto"] = data["estado"]
    data["riesgo_sugerido"] = suggest_risk(data)
    return data


def _notion_headers(settings: Settings) -> dict[str, str]:
    """Construye cabeceras para la API de Notion."""

    return {
        "Authorization": f"Bearer {settings.notion_token}",
        "Notion-Version": settings.notion_version,
        "Content-Type": "application/json",
    }


def query_notion_database() -> list[dict]:
    """Consulta la base de datos de Notion y devuelve proyectos normalizados."""

    settings = load_settings()
    errors = validate_notion_settings(settings)
    if errors:
        raise ValueError(" ".join(errors))

    database_id = settings.notion_database_id
    assert database_id is not None
    url = f"https://api.notion.com/v1/databases/{database_id}/query"

    projects: list[dict] = []
    payload: dict[str, Any] = {}

    while True:
        try:
            response = requests.post(url, headers=_notion_headers(settings), json=payload, timeout=30)
        except requests.RequestException as exc:
            raise RuntimeError(f"No fue posible conectar con Notion: {exc}") from exc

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

