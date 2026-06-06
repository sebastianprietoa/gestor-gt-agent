"""Punto de entrada del MVP de Gestor GT."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.agent import generate_ai_report
from src.config import (
    can_create_output_dir,
    get_openai_status,
    load_settings,
    validate_notion_settings,
    validate_prompt_exists,
)
from src.formatter import save_report
from src.notion_client import query_notion_database
from src.teams_client import send_to_teams


def _build_parser() -> argparse.ArgumentParser:
    """Construye el parser del CLI."""

    parser = argparse.ArgumentParser(description="Gestor GT Agent")
    parser.add_argument("--check", action="store_true", help="Valida la configuración sin generar reporte")
    parser.add_argument(
        "--output",
        default="outputs/reporte_semanal.txt",
        help="Ruta de salida del reporte",
    )
    parser.add_argument("--send-teams", action="store_true", help="Intenta publicar el reporte en Teams")
    parser.add_argument("--no-ai", action="store_true", help="Fuerza el reporte básico sin OpenAI")
    parser.add_argument(
        "--days-threshold",
        type=int,
        default=7,
        help="Cantidad de días para considerar una entrega próxima a vencer",
    )
    return parser


def _check_configuration(output_path: str) -> int:
    """Valida configuración, archivos y carpetas sin generar reporte."""

    settings = load_settings()
    print(f".env presente: {'sí' if settings.env_exists else 'no'}")

    notion_errors = validate_notion_settings(settings)
    if notion_errors:
        for error in notion_errors:
            print(f"Error de Notion: {error}")
    else:
        print("Notion configurado correctamente.")

    print(get_openai_status(settings))
    print(f"Prompt existe: {'sí' if validate_prompt_exists() else 'no'}")
    print(f"Carpeta de salida lista: {'sí' if can_create_output_dir(output_path) else 'no'}")

    if notion_errors:
        return 1
    return 0


def main() -> None:
    """Ejecuta el flujo completo del MVP."""

    parser = _build_parser()
    args = parser.parse_args()

    if args.check:
        sys.exit(_check_configuration(args.output))

    settings = load_settings()
    notion_errors = validate_notion_settings(settings)
    if notion_errors:
        for error in notion_errors:
            print(f"Error de configuración: {error}")
        sys.exit(1)

    projects = query_notion_database()
    print(f"Se leyeron {len(projects)} proyectos desde Notion.")

    report = generate_ai_report(projects, days_threshold=args.days_threshold, no_ai=args.no_ai)
    save_report(report, args.output)
    print(f"Reporte generado correctamente en {args.output}")

    if args.send_teams:
        sent = send_to_teams(report)
        if not sent:
            print("No se pudo publicar en Teams, pero el reporte local ya fue generado.")


if __name__ == "__main__":
    main()

