"""Generación del reporte con OpenAI y fallback local."""

from __future__ import annotations

from pathlib import Path

from src.config import load_settings
from src.formatter import format_projects_for_prompt, generate_basic_report


def _load_prompt() -> str:
    """Carga el prompt base del agente."""

    prompt_path = Path(__file__).resolve().parents[1] / "prompts" / "gestor_gt_system_prompt.md"
    return prompt_path.read_text(encoding="utf-8")


def generate_ai_report(projects: list[dict], days_threshold: int = 7, no_ai: bool = False) -> str:
    """Genera un reporte con IA o usa el reporte básico como respaldo."""

    settings = load_settings()
    if no_ai or not settings.openai_api_key:
        if not settings.openai_api_key and not no_ai:
            print("Aviso: no se encontró OPENAI_API_KEY. Se generará un reporte básico.")
        return generate_basic_report(projects, days_threshold=days_threshold)

    prompt = _load_prompt()
    project_block = format_projects_for_prompt(projects)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        response = client.responses.create(
            model=settings.openai_model,
            input=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": (
                        "Genera un reporte semanal estructurado con las secciones pedidas. "
                        "No inventes datos.\n\n"
                        f"Proyectos:\n{project_block}"
                    ),
                },
            ],
        )
        return response.output_text.strip()
    except Exception as exc:  # pragma: no cover - fallback defensivo ante API externa
        print(f"Aviso: OpenAI falló y se usará el reporte básico. Detalle: {exc}")
        return generate_basic_report(projects, days_threshold=days_threshold)
