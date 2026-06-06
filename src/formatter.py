"""Formateo de proyectos y generación de reportes básicos."""

from __future__ import annotations

from collections import Counter
from pathlib import Path


def format_projects_for_prompt(projects: list[dict]) -> str:
    """Convierte los proyectos a un bloque de texto fácil de usar por IA."""

    if not projects:
        return "No hay proyectos disponibles."

    lines: list[str] = []
    for index, project in enumerate(projects, start=1):
        lines.append(f"Proyecto {index}:")
        for key, value in project.items():
            lines.append(f"- {key}: {value}")
        lines.append("")
    return "\n".join(lines).strip()


def _group_by_field(projects: list[dict], field: str) -> Counter:
    """Agrupa proyectos por un campo concreto."""

    counter: Counter = Counter()
    for project in projects:
        value = project.get(field) or "Sin datos"
        counter[value] += 1
    return counter


def generate_basic_report(projects: list[dict]) -> str:
    """Genera un reporte local sencillo sin depender de IA."""

    total = len(projects)
    by_status = _group_by_field(projects, "estado_proyecto")
    risky_projects = [p for p in projects if str(p.get("riesgo", "")).lower() in {"alto", "crítico", "critico"}]
    client_pending = [p for p in projects if p.get("pendiente_cliente")]
    internal_pending = [p for p in projects if p.get("pendiente_interno")]
    next_milestones = [p for p in projects if p.get("proximo_hito") or p.get("fecha_proximo_hito")]

    lines = [
        "1. Resumen general",
        f"- Total de proyectos: {total}",
        f"- Proyectos con riesgo alto o crítico: {len(risky_projects)}",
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

    lines += [
        "",
        "3. Proyectos con riesgo alto o crítico",
    ]
    if risky_projects:
        for project in risky_projects:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} ({project.get('cliente', 'Sin cliente')})")
    else:
        lines.append("- Ninguno")

    lines += [
        "",
        "4. Proyectos con pendiente cliente",
    ]
    if client_pending:
        for project in client_pending:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} | {project.get('cliente', 'Sin cliente')}")
    else:
        lines.append("- Ninguno")

    lines += [
        "",
        "5. Proyectos con pendiente interno",
    ]
    if internal_pending:
        for project in internal_pending:
            lines.append(f"- {project.get('proyecto', 'Sin nombre')} | {project.get('cliente', 'Sin cliente')}")
    else:
        lines.append("- Ninguno")

    lines += [
        "",
        "6. Próximos hitos",
    ]
    if next_milestones:
        for project in next_milestones:
            milestone = project.get("proximo_hito", "Sin hito")
            milestone_date = project.get("fecha_proximo_hito", "Sin fecha")
            lines.append(f"- {project.get('proyecto', 'Sin nombre')}: {milestone} ({milestone_date})")
    else:
        lines.append("- Ninguno")

    lines += [
        "",
        "7. Acciones recomendadas",
    ]
    if risky_projects:
        lines.append("- Revisar primero los proyectos con riesgo alto o crítico.")
    if client_pending:
        lines.append("- Contactar a los clientes con pendientes abiertos.")
    if internal_pending:
        lines.append("- Priorizar tareas internas bloqueantes.")
    if not any([risky_projects, client_pending, internal_pending]):
        lines.append("- Mantener seguimiento semanal estándar.")

    return "\n".join(lines).strip()


def save_report(report: str, output_path: str) -> None:
    """Guarda el reporte en disco creando la carpeta si hace falta."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
