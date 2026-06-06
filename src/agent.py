"""Generación del reporte usando OpenAI o fallback local."""

from __future__ import annotations

from pathlib import Path

from openai import OpenAI

from src.formatter import format_projects_for_prompt, generate_basic_report
from src.notion_client import get_env_var


def _load_prompt() -> str:
    """Carga el prompt base del agente desde disco."""

    prompt_path = Path(__file__).resolve().parents[1] / "prompts" / "gestor_gt_system_prompt.md"
    return prompt_path.read_text(encoding="utf-8")


def generate_ai_report(projects: list[dict]) -> str:
    """Genera el reporte con IA si hay clave, o usa el fallback básico."""

    api_key = get_env_var("OPENAI_API_KEY", required=False)
    if not api_key:
        print("Aviso: no se encontró OPENAI_API_KEY. Se generará un reporte básico.")
        return generate_basic_report(projects)

    model = get_env_var("OPENAI_MODEL", required=False) or "gpt-5.5"
    try:
        client = OpenAI(api_key=api_key)
    except Exception as exc:  # pragma: no cover - validación defensiva de cliente externo
        print(f"Aviso: no fue posible inicializar OpenAI. Se usará el reporte básico. Detalle: {exc}")
        return generate_basic_report(projects)

    prompt = _load_prompt()
    project_block = format_projects_for_prompt(projects)

    try:
        response = client.responses.create(
            model=model,
            input=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": (
                        "Genera un reporte semanal estructurado con las secciones solicitadas. "
                        "Usa solo la información disponible.\n\n"
                        f"Proyectos:\n{project_block}"
                    ),
                },
            ],
        )
    except Exception as exc:  # pragma: no cover - manejo defensivo de API externa
        print(f"Aviso: OpenAI falló y se usará el reporte básico. Detalle: {exc}")
        return generate_basic_report(projects)

    return response.output_text.strip()


def check_openai_configuration() -> str:
    """Valida que la API key exista y que el cliente pueda inicializarse."""

    api_key = get_env_var("OPENAI_API_KEY", required=False)
    if not api_key:
        return "OPENAI_API_KEY no configurada. Se usará reporte básico."

    model = get_env_var("OPENAI_MODEL", required=False) or "gpt-5.5"
    OpenAI(api_key=api_key)
    return f"OpenAI configurado correctamente con el modelo {model}."
