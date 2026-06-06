# Gestor GT Agent

`Gestor GT Agent` es la base inicial de un agente interno de Greenticket para leer proyectos desde Notion y generar un reporte semanal en texto.

Este MVP inicial:
- carga variables desde `.env`;
- consulta la base de datos de Notion `Proyectos GTK`;
- extrae campos relevantes por proyecto;
- genera un reporte estructurado;
- guarda el resultado en `outputs/reporte_semanal.txt`.

## Requisitos

- Python 3.11 o superior
- Acceso a una base de datos de Notion

## Crear entorno virtual

```bash
python -m venv .venv
```

Activar en Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

## Instalar dependencias

```bash
pip install -r requirements.txt
```

## Configurar `.env`

Copia `.env.example` a `.env` y completa los valores requeridos.

Variables esperadas:

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `NOTION_TOKEN`
- `NOTION_DATABASE_ID`
- `NOTION_VERSION`

Si no existe `OPENAI_API_KEY`, el proyecto genera un reporte básico sin IA para probar el flujo local.

## Verificar configuración

```bash
python -m src.main --check
```

Este comando valida la configuración de Notion y confirma si OpenAI está disponible cuando existe `OPENAI_API_KEY`.

## Ejecutar el MVP

```bash
python -m src.main
```

## Salida esperada

Al finalizar, el script crea o actualiza:

```text
outputs/reporte_semanal.txt
```

Y muestra un mensaje similar a:

```text
Se leyeron X proyectos desde Notion.
Reporte generado correctamente en outputs/reporte_semanal.txt
```

## Estructura principal

- `src/notion_client.py`: conexión y extracción de datos desde Notion.
- `src/formatter.py`: formateo y reporte básico en texto.
- `src/agent.py`: generación del reporte con OpenAI o fallback local.
- `src/main.py`: punto de entrada del MVP.

## Próximas integraciones

Este repositorio queda preparado para futuras conexiones con:

- Microsoft Teams
- Outlook
- OneDrive

Por ahora, esas integraciones no se implementan todavía.

