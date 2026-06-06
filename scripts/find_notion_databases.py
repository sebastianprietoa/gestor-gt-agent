"""Lista bases de datos accesibles por la integración de Notion."""

from __future__ import annotations

import os

import requests

from src.config import _load_env_file


def main() -> None:
    """Consulta /v1/search y muestra las bases accesibles."""

    _load_env_file()
    token = os.getenv("NOTION_TOKEN")
    version = os.getenv("NOTION_VERSION") or "2022-06-28"

    if not token:
        print("Falta NOTION_TOKEN en el archivo .env.")
        return

    url = "https://api.notion.com/v1/search"
    headers = {
        "Authorization": f"Bearer {token}",
        "Notion-Version": version,
        "Content-Type": "application/json",
    }
    payload = {
        "filter": {"property": "object", "value": "database"},
        "page_size": 100,
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"No fue posible consultar Notion: {exc}")
        return

    data = response.json()
    results = data.get("results", [])
    if not results:
        print("No se encontraron bases de datos accesibles.")
        print("Revisa si la integración fue compartida con la base.")
        return

    for item in results:
        title = ""
        properties = item.get("title", [])
        if isinstance(properties, list):
            title = "".join(part.get("plain_text", "") for part in properties).strip()
        database_id = item.get("id", "")
        url_value = item.get("url", "")
        print(f"Nombre: {title or 'Sin nombre'}")
        print(f"ID: {database_id}")
        if url_value:
            print(f"URL: {url_value}")
        print("-" * 40)


if __name__ == "__main__":
    main()

