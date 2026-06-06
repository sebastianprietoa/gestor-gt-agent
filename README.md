# Gestor GT Agent

`Gestor GT Agent` es un MVP para Greenticket que lee proyectos desde Notion, los normaliza y genera un reporte semanal con IA o un respaldo básico local.

## Fase actual

Notion + OpenAI + reporte local + publicación opcional en Teams.

## Arquitectura actual

- `src/config.py`: carga y valida configuración.
- `src/models.py`: modelo interno de proyecto.
- `src/risk.py`: sugerencia de riesgo según reglas simples.
- `src/notion_client.py`: consulta la base de datos de Notion y normaliza proyectos.
- `src/formatter.py`: crea reportes básicos y guarda archivos.
- `src/agent.py`: genera el reporte con OpenAI o fallback.
- `src/teams_client.py`: publicación opcional en Teams con webhook.
- `src/main.py`: orquesta el flujo y soporta `--check`.
- `scripts/find_notion_databases.py`: lista bases accesibles por la integración.
- `scripts/run_weekly_report.py`: acceso rápido para correr el reporte semanal.

## Requisitos

- Python 3.11+
- `requests`
- `openai`
- `pytest`

## Crear entorno virtual

```bash
python -m venv .venv
```

En Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

## Instalar dependencias

```bash
pip install -r requirements.txt
```

## Configurar `.env`

Copia `.env.example` a `.env` y completa:

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `NOTION_TOKEN`
- `NOTION_DATABASE_ID`
- `NOTION_VERSION`
- `TEAMS_WEBHOOK_URL` si vas a publicar en Teams

Valores por defecto:

- `OPENAI_MODEL=gpt-5.5`
- `NOTION_VERSION=2022-06-28`

## Crear la integración de Notion

1. Crea una integración interna en Notion.
2. Copia su token en `NOTION_TOKEN`.
3. Comparte la base `Proyectos GTK` con esa integración.
4. Obtén el `NOTION_DATABASE_ID` desde la URL de la base.

Si necesitas descubrir bases accesibles:

```bash
python scripts/find_notion_databases.py
```

## Compatibilidad con esquema importado de Notion

La base importada `Proyectos GTK` puede usar nombres de columnas distintos al esquema ideal.
El parser soporta ambos formatos y reconoce alias como:

- `🙂 Clientes GTK` para `cliente`
- `Área` y `Área 1` para `tipo_proyecto`
- `Encargado` y `Encargado 1` para `responsable`
- `Estado` para `estado`
- `Timeline` y `Fecha de Ejecución` para `fecha_entrega`
- `Detalle` para `proximo_hito`
- `Link carpeta` para `link_carpeta`
- `Checkbox` y `Checkbox 1` para `pendiente_cliente`

Si una columna no existe, el flujo no falla y deja el valor vacío.

## Verificar configuración

```bash
python -m src.main --check
```

Este modo valida:

- existencia de `.env`;
- variables requeridas;
- configuración de Notion;
- configuración de OpenAI si hay API key;
- existencia del prompt;
- carpeta de salida.

## Generar reporte

```bash
python -m src.main --output outputs/reporte_semanal.txt
```

Reporte sin IA:

```bash
python -m src.main --no-ai
```

Enviar a Teams:

```bash
python -m src.main --send-teams
```

Ajustar el umbral de próximos vencimientos:

```bash
python -m src.main --days-threshold 14
```

Acceso rápido semanal:

```bash
python scripts/run_weekly_report.py
```

## Comandos para visualizar

Ver estructura del proyecto:

```bash
Get-ChildItem -Recurse -File
```

Ver el reporte generado:

```bash
Get-Content outputs/reporte_semanal.txt
```

Ver configuración sin generar reporte:

```bash
python -m src.main --check
```

Ver las bases de datos de Notion accesibles:

```bash
python scripts/find_notion_databases.py
```

Ver el estado de los archivos en Git:

```bash
git status --short
```

## Probar sin publicar realmente

Usa `--no-ai` para evitar OpenAI, o deja `TEAMS_WEBHOOK_URL` vacío para que el envío a Teams se omita sin fallar.

## Advertencia de seguridad

No compartas webhooks reales ni tokens en chats, capturas o archivos versionados. Mantén `.env` solo en local.

## Ejecutar tests

```bash
pytest
```

## Salida esperada

El reporte final se guarda en:

```text
outputs/reporte_semanal.txt
```

## Próximas fases

1. Outlook para correos y calendario.
2. OneDrive/SharePoint para validación documental.
3. Microsoft Graph para integración robusta.
4. Automatización semanal programada.

