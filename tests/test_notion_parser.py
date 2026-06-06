from src.notion_client import extract_project_from_page


def test_extract_project_from_page_handles_missing_fields():
    project = extract_project_from_page({"properties": {}})
    assert project["cliente"] == ""
    assert project["proyecto"] == ""
    assert project["pendiente_cliente"] is False


def test_extract_project_from_page_reads_common_property_types():
    page = {
        "url": "https://notion.so/page",
        "properties": {
            "Cliente": {"title": [{"plain_text": "Cliente A"}]},
            "Proyecto": {"title": [{"plain_text": "Proyecto A"}]},
            "Tipo de proyecto": {"select": {"name": "Ambiental"}},
            "Responsable": {"people": [{"name": "Ana"}]},
            "Estado proyecto": {"status": {"name": "En curso"}},
            "Fecha entrega": {"date": {"start": "2026-06-01"}},
            "Riesgo": {"multi_select": [{"name": "Alto"}]},
            "Próximo hito": {"rich_text": [{"plain_text": "Enviar informe"}]},
            "Fecha próximo hito": {"date": {"start": "2026-06-10"}},
            "Pendiente cliente": {"checkbox": True},
            "Pendiente interno": {"checkbox": False},
            "Link carpeta OneDrive/Teams": {"url": "https://example.com"},
            "Última actualización": {"date": {"start": "2026-06-05"}},
        },
    }

    project = extract_project_from_page(page)
    assert project["cliente"] == "Cliente A"
    assert project["proyecto"] == "Proyecto A"
    assert project["tipo_proyecto"] == "Ambiental"
    assert project["responsable"] == "Ana"
    assert project["estado"] == "En curso"
    assert project["estado_proyecto"] == "En curso"
    assert project["fecha_entrega"] == "2026-06-01"
    assert project["riesgo"] == "Alto"
    assert project["proximo_hito"] == "Enviar informe"
    assert project["fecha_proximo_hito"] == "2026-06-10"
    assert project["pendiente_cliente"] is True
    assert project["pendiente_interno"] is False
    assert project["link_carpeta"] == "https://example.com"
    assert project["ultima_actualizacion"] == "2026-06-05"
    assert project["url"] == "https://notion.so/page"


def test_extract_project_from_page_reads_imported_notion_schema():
    page = {
        "url": "https://notion.so/imported",
        "properties": {
            "🙂 Clientes GTK": {"title": [{"plain_text": "Greenticket"}]},
            "Proyecto": {"title": [{"plain_text": "Huella corporativa Austral"}]},
            "Área": {"select": {"name": "Huella corporativa"}},
            "Encargado": {"people": [{"name": "Belén"}]},
            "Encargado 1": {"people": [{"name": "Fernando Toledo"}]},
            "Equipo": {"multi_select": [{"name": "Belén"}, {"name": "Fernando Toledo"}]},
            "Timeline": {"date": {"start": "2026-06-10"}},
            "Detalle": {"rich_text": [{"plain_text": "Entregar informe final"}]},
            "Link carpeta": {"url": "https://example.com/carpeta"},
            "Estado": {"status": {"name": "En proceso"}},
            "Estado proyecto": {"status": {"name": "En proceso"}},
            "Entregable final": {"multi_select": [{"name": "Informe corto"}]},
            "Entregable específico": {"multi_select": [{"name": "Dashboard"}]},
            "Factura": {"checkbox": True},
            "Fecha de Ejecución": {"date": {"start": "2026-06-12"}},
        },
    }

    project = extract_project_from_page(page)
    assert project["cliente"] == "Greenticket"
    assert project["proyecto"] == "Huella corporativa Austral"
    assert project["tipo_proyecto"] == "Huella corporativa"
    assert project["responsable"] == "Belén"
    assert project["estado"] == "En proceso"
    assert project["fecha_entrega"] == "2026-06-10"
    assert project["proximo_hito"] == "Entregar informe final"
    assert project["link_carpeta"] == "https://example.com/carpeta"
    assert project["pendiente_cliente"] is False
    assert project["pendiente_interno"] is False
    assert project["url"] == "https://notion.so/imported"


def test_extract_project_from_page_does_not_fail_when_column_missing():
    page = {
        "properties": {
            "Proyecto": {"title": [{"plain_text": "Proyecto sin extras"}]},
        }
    }

    project = extract_project_from_page(page)
    assert project["proyecto"] == "Proyecto sin extras"
    assert project["cliente"] == ""
    assert project["link_carpeta"] == ""
