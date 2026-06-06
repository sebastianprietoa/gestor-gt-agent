"""Acceso rápido para ejecutar el reporte semanal."""

from __future__ import annotations

from src.agent import generate_ai_report
from src.config import load_settings, validate_notion_settings
from src.formatter import save_report
from src.notion_client import query_notion_database
from src.teams_client import send_to_teams


def main() -> None:
    """Ejecuta el flujo semanal con opción de Teams si existe webhook."""

    settings = load_settings()
    errors = validate_notion_settings(settings)
    if errors:
        for error in errors:
            print(f"Error de configuración: {error}")
        return

    projects = query_notion_database()
    report = generate_ai_report(projects)
    output_path = "outputs/reporte_semanal.txt"
    save_report(report, output_path)
    print(f"Reporte generado correctamente en {output_path}")

    if settings.teams_webhook_url:
        send_to_teams(report)


if __name__ == "__main__":
    main()

