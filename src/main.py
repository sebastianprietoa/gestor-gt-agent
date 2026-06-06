"""Punto de entrada del MVP de Gestor GT."""

from __future__ import annotations

import argparse
import sys

from src.agent import check_openai_configuration, generate_ai_report
from src.formatter import save_report
from src.notion_client import (
    load_environment,
    query_notion_database,
    validate_notion_config,
)


OUTPUT_PATH = "outputs/reporte_semanal.txt"


def _build_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos del CLI."""

    parser = argparse.ArgumentParser(description="Gestor GT Agent")
    parser.add_argument("--check", action="store_true", help="Valida configuración sin generar reporte")
    return parser


def main() -> None:
    """Ejecuta el flujo completo: Notion -> reporte -> archivo local."""

    load_environment()
    parser = _build_parser()
    args = parser.parse_args()

    try:
        validate_notion_config()
    except ValueError as exc:
        print(f"Error de configuración de Notion: {exc}")
        sys.exit(1)

    if args.check:
        print("Configuración de Notion verificada correctamente.")
        print(check_openai_configuration())
        return

    projects = query_notion_database()
    print(f"Se leyeron {len(projects)} proyectos desde Notion.")
    report = generate_ai_report(projects)
    save_report(report, OUTPUT_PATH)
    print(f"Reporte generado correctamente en {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
