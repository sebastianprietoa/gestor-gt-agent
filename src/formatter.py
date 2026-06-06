"""Formateo de proyectos y generación de reportes básicos."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from datetime import date, datetime, timedelta


def _parse_date(value: str) -> date | None:
    """Convierte una fecha ISO en date."""

    if not value:
        return None
    try:
        return datetime.fromisoformat(value.split("T")[0]).date()
    except ValueError:
        return None


def _base_project(project: dict) -> dict:
    """Devuelve un proyecto con llaves consistentes."""

    return {
        "cliente": project.get("cliente", ""),
        "proyecto": project.get("proyecto", ""),
        "tipo_proyecto": project.get("tipo_proyecto", ""),
        "responsable": project.get("responsable", ""),
        "estado": project.get("estado", project.get("estado_proyecto", "")),
        "fecha_entrega": project.get("fecha_entrega", ""),
        "riesgo": project.get("riesgo", ""),
        "riesgo_sugerido": project.get("riesgo_sugerido", ""),
        "proximo_hito": project.get("proximo_hito", ""),
        "fecha_proximo_hito": project.get("fecha_proximo_hito", ""),
        "pendiente_cliente": bool(project.get("pendiente_cliente")),
        "pendiente_interno": bool(project.get("pendiente_interno")),
        "link_carpeta": project.get("link_carpeta", ""),
        "ultima_actualizacion": project.get("ultima_actualizacion", ""),
        "url": project.get("url", ""),
    }


def _project_risk_label(project: dict) -> str:
    """Devuelve el riesgo principal del proyecto."""

    return (project.get("riesgo_sugerido") or project.get("riesgo") or "").strip()


def format_projects_for_prompt(projects: list[dict]) -> str:
    """Convierte los proyectos a un texto claro para el modelo."""

    if not projects:
        return "No hay proyectos disponibles."

    lines: list[str] = []
    for index, raw_project in enumerate(projects, start=1):
        project = _base_project(raw_project)
        lines.append(f"Proyecto {index}")
        for key, value in project.items():
            lines.append(f"- {key}: {value}")
        lines.append("")
    return "\n".join(lines).strip()


def _group_by_field(projects: list[dict], field: str) -> Counter:
    """Agrupa proyectos por un campo dado."""

    counter: Counter = Counter()
    for project in projects:
        counter[project.get(field) or "Sin datos"] += 1
    return counter


def _is_due_within(project: dict, days_threshold: int) -> bool:
    """Determina si una entrega vence dentro del rango indicado."""

    due_date = _parse_date(project.get("fecha_entrega", ""))
    if not due_date:
        return False
    today = date.today()
    return today <= due_date <= today + timedelta(days=days_threshold)


def _is_overdue(project: dict) -> bool:
    """Determina si una entrega ya venció."""

    due_date = _parse_date(project.get("fecha_entrega", ""))
    if not due_date:
        return False
    today = date.today()
    estado = (project.get("estado", "") or "").lower()
    return due_date < today and estado not in {"terminado", "enviado a cliente", "enviado"}


def generate_basic_report(projects: list[dict], days_threshold: int = 7) -> str:
    """Genera un reporte simple sin depender de IA."""

    normalized = [_base_project(project) for project in projects]
    total = len(normalized)
    by_status = _group_by_field(normalized, "estado")
    risky_projects = [project for project in normalized if _project_risk_label(project).lower() in {"alto", "crítico", "critico"}]
    overdue_projects = [project for project in normalized if _is_overdue(project)]
    due_soon_projects = [project for project in normalized if _is_due_within(project, days_threshold)]
    client_pending = [project for project in normalized if project.get("pendiente_cliente")]
    internal_pending = [project for project in normalized if project.get("pendiente_interno")]
    milestones = [project for project in normalized if project.get("proximo_hito") or project.get("fecha_proximo_hito")]

    lines = [
        "1. Resumen general",
        f"- Total de proyectos: {total}",
        f"- Proyectos con riesgo alto o crítico: {len(risky_projects)}",
        f"- Proyectos con entrega vencida: {len(overdue_projects)}",
        f"- Proyectos próximos a vencer en {days_threshold} días: {len(due_soon_projects)}",
        f"- Proyectos con pendiente cliente: {len(client_pending)}",
        f"- Proyectos con pendiente interno: {len(internal_pending)}",
        "",
        "2. Proyectos por estado",
    ]

    if by_status:
        for status, count in by_status.items():
            lines.append(f"- {status}: {count}")
    else:
        lines.append("- Sin datos disponibles")

    lines += ["", "3. Proyectos con riesgo alto o crítico"]
    if risky_projects:
        for project in risky_projects:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} ({project.get('cliente', 'Sin cliente')})")
    else:
        lines.append("- Ninguno")

    lines += ["", "4. Proyectos con entrega vencida"]
    if overdue_projects:
        for project in overdue_projects:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} | entrega {project.get('fecha_entrega', 'sin fecha')}")
    else:
        lines.append("- Ninguno")

    lines += [f"", f"5. Proyectos próximos a vencer en {days_threshold} días"]
    if due_soon_projects:
        for project in due_soon_projects:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} | entrega {project.get('fecha_entrega', 'sin fecha')}")
    else:
        lines.append("- Ninguno")

    lines += ["", "6. Pendientes del cliente"]
    if client_pending:
        for project in client_pending:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} | {project.get('cliente', 'Sin cliente')}")
    else:
        lines.append("- Ninguno")

    lines += ["", "7. Pendientes internos"]
    if internal_pending:
        for project in internal_pending:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} | {project.get('cliente', 'Sin cliente')}")
    else:
        lines.append("- Ninguno")

    lines += ["", "8. Próximos hitos"]
    if milestones:
        for project in milestones:
            lines.append(
                f"- {project.get('proyecto', 'Sin nombre')}: "
                f"{project.get('proximo_hito', 'Sin hito')} "
                f"({project.get('fecha_proximo_hito', 'Sin fecha')})"
            )
    else:
        lines.append("- Ninguno")

    lines += ["", "9. Acciones recomendadas"]
    if overdue_projects:
        lines.append("- Atender primero las entregas vencidas.")
    if due_soon_projects:
        lines.append("- Priorizar los proyectos próximos a vencer.")
    if client_pending:
        lines.append("- Contactar clientes para destrabar información pendiente.")
    if internal_pending:
        lines.append("- Resolver bloqueos internos antes del próximo corte semanal.")
    if not any([overdue_projects, due_soon_projects, client_pending, internal_pending]):
        lines.append("- Mantener seguimiento semanal estándar.")

    lines += ["", "10. Borradores de seguimiento sugeridos"]
    if client_pending:
        lines.append("- Redactar seguimiento al cliente para pedir información faltante.")
    if overdue_projects:
        lines.append("- Redactar aviso interno de urgencia para proyectos vencidos.")
    if not any([client_pending, overdue_projects]):
        lines.append("- No se requieren borradores prioritarios.")

    return "\n".join(lines).strip()


def save_report(report: str, output_path: str) -> None:
    """Guarda el reporte en disco creando la carpeta si hace falta."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")

