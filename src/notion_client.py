"""Cliente ligero para consultar y normalizar datos desde Notion."""

from __future__ import annotations

from typing import Any

import requests

from src.config import Settings, load_settings, validate_notion_settings
from src.models import Project
from src.risk import suggest_risk


FIELD_ALIASES: dict[str, list[str]] = {
    "cliente": ["Cliente", "🙂 Clientes GTK"],
    "proyecto": ["Proyecto"],
    "tipo_proyecto": ["Tipo de proyecto", "Área", "Área 1"],
    "responsable": ["Responsable", "Encargado", "Encargado 1"],
    "estado": ["Estado proyecto", "Estado"],
    "fecha_entrega": ["Fecha entrega", "Timeline", "Fecha de Ejecución"],
    "riesgo": ["Riesgo"],
    "proximo_hito": ["Próximo hito", "Detalle"],
    "fecha_proximo_hito": ["Fecha próximo hito"],
    "pendiente_cliente": ["Pendiente cliente", "Checkbox", "Checkbox 1"],
    "pendiente_interno": ["Pendiente interno"],
    "link_carpeta": ["Link carpeta OneDrive/Teams", "Link carpeta"],
    "ultima_actualizacion": ["Última actualización"],
}


def _property_data(page: dict, name: str) -> dict | None:
    """Obtiene una propiedad de Notion si existe."""

    properties = page.get("properties", {})
    value = properties.get(name)
    return value if isinstance(value, dict) else None


def get_first_property(page: dict, aliases: list[str]) -> dict | None:
    """Devuelve la primera propiedad existente entre varios alias."""

    for alias in aliases:
        property_data = _property_data(page, alias)
        if property_data is not None:
            return property_data
    return None


def _title_value(property_data: dict | None) -> str:
    """Lee el valor de una propiedad title."""

    if not property_data:
        return ""
    return "".join(part.get("plain_text", "") for part in property_data.get("title", [])).strip()


def _rich_text_value(property_data: dict | None) -> str:
    """Lee el valor de una propiedad rich_text."""

    if not property_data:
        return ""
    for key in ("rich_text", "text"):
        parts = property_data.get(key, [])
        if isinstance(parts, list) and parts:
            return "".join(part.get("plain_text", "") for part in parts).strip()
    return ""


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


def _property_value(property_data: dict | None, field_name: str) -> str | bool:
    """Extrae el valor más útil según el tipo de propiedad."""

    if field_name in {"pendiente_cliente", "pendiente_interno"}:
        return _checkbox_value(property_data)
    if field_name == "fecha_entrega" or field_name == "fecha_proximo_hito" or field_name == "ultima_actualizacion":
        return _date_value(property_data)
    if field_name in {"cliente", "proyecto"}:
        return _title_value(property_data)
    if field_name == "responsable":
        return _people_value(property_data)
    if field_name == "link_carpeta":
        return _url_value(property_data)
    if field_name in {"tipo_proyecto", "estado", "riesgo"}:
        return _select_like_value(property_data)
    if field_name == "proximo_hito":
        return _rich_text_value(property_data)
    return ""


def extract_project_from_page(page: dict) -> dict:
    """Normaliza una página de Notion al formato interno del proyecto."""

    resolved_properties = {
        field_name: get_first_property(page, aliases)
        for field_name, aliases in FIELD_ALIASES.items()
    }

    project = Project(
        cliente=_property_value(resolved_properties["cliente"], "cliente"),
        proyecto=_property_value(resolved_properties["proyecto"], "proyecto"),
        tipo_proyecto=_property_value(resolved_properties["tipo_proyecto"], "tipo_proyecto"),
        responsable=_property_value(resolved_properties["responsable"], "responsable"),
        estado=_property_value(resolved_properties["estado"], "estado"),
        fecha_entrega=_property_value(resolved_properties["fecha_entrega"], "fecha_entrega"),
        riesgo=_property_value(resolved_properties["riesgo"], "riesgo"),
        proximo_hito=_property_value(resolved_properties["proximo_hito"], "proximo_hito"),
        fecha_proximo_hito=_property_value(
            resolved_properties["fecha_proximo_hito"], "fecha_proximo_hito"
        ),
        pendiente_cliente=_property_value(resolved_properties["pendiente_cliente"], "pendiente_cliente"),
        pendiente_interno=_property_value(resolved_properties["pendiente_interno"], "pendiente_interno"),
        link_carpeta=_property_value(resolved_properties["link_carpeta"], "link_carpeta"),
        ultima_actualizacion=_property_value(
            resolved_properties["ultima_actualizacion"], "ultima_actualizacion"
        ),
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
