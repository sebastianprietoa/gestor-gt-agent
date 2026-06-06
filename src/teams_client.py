"""Cliente opcional para publicar reportes en Microsoft Teams."""

from __future__ import annotations

import os

import requests

from src.config import _load_env_file


def _masked_webhook(url: str | None) -> str:
    """Oculta el webhook al registrar mensajes."""

    if not url:
        return ""
    return url[:12] + "..." if len(url) > 12 else "***"


def send_to_teams(message: str) -> bool:
    """Envía un mensaje a Teams usando un webhook si está configurado."""

    _load_env_file()
    webhook_url = os.getenv("TEAMS_WEBHOOK_URL")
    if not webhook_url:
        print("TEAMS_WEBHOOK_URL no está configurado. Se omite el envío a Teams.")
        return False

    try:
        response = requests.post(webhook_url, json={"text": message}, timeout=30)
        if not response.ok:
            print(f"No fue posible enviar el reporte a Teams. Estado: {response.status_code}")
            return False
    except requests.RequestException as exc:
        print(f"No fue posible enviar el reporte a Teams: {exc}")
        return False

    print(f"Reporte enviado a Teams correctamente ({_masked_webhook(webhook_url)}).")
    return True

