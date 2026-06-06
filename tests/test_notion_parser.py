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

