"""Clasificación simple de riesgo para proyectos."""

from __future__ import annotations

from datetime import date, datetime, timedelta


def _parse_date(value: str) -> date | None:
    """Convierte una fecha ISO a date."""

    if not value:
        return None
    try:
        return datetime.fromisoformat(value.split("T")[0]).date()
    except ValueError:
        return None


def _normalize_text(value: str) -> str:
    return (value or "").strip().lower()


def suggest_risk(project: dict, today: date | None = None, days_threshold: int = 7) -> str:
    """Sugiere un riesgo simple sin sobrescribir el de Notion."""

    today = today or date.today()
    estado = _normalize_text(project.get("estado", project.get("estado_proyecto", "")))
    riesgo_notion = _normalize_text(project.get("riesgo", ""))
    fecha_entrega = _parse_date(project.get("fecha_entrega", ""))
    pendiente_cliente = bool(project.get("pendiente_cliente"))
    pendiente_interno = bool(project.get("pendiente_interno"))

    if fecha_entrega and fecha_entrega < today and estado not in {"terminado", "enviado a cliente", "enviado"}:
        return "Crítico"

    if fecha_entrega and fecha_entrega <= today + timedelta(days=days_threshold) and estado not in {
        "revisión",
        "revision",
        "enviado",
        "enviado a cliente",
        "terminado",
    }:
        return "Alto"

    if pendiente_cliente and estado in {"levantamiento", "información incompleta", "informacion incompleta"}:
        return "Alto"

    if pendiente_interno:
        return "Medio"

    if riesgo_notion:
        return project.get("riesgo", "") or "Bajo"

    return "Bajo"

