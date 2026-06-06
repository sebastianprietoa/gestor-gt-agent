from src.formatter import generate_basic_report


def test_generate_basic_report_with_empty_list():
    report = generate_basic_report([])
    assert "Resumen general" in report


def test_generate_basic_report_detects_high_risk_projects():
    projects = [
        {
            "proyecto": "Proyecto A",
            "cliente": "Cliente 1",
            "riesgo": "Alto",
            "estado_proyecto": "En curso",
            "pendiente_cliente": False,
            "pendiente_interno": False,
        }
    ]
    report = generate_basic_report(projects)
    assert "Proyecto A" in report
    assert "riesgo alto o crítico" in report.lower()


def test_generate_basic_report_includes_client_pending():
    projects = [
        {
            "proyecto": "Proyecto B",
            "cliente": "Cliente 2",
            "riesgo": "Bajo",
            "estado_proyecto": "En curso",
            "pendiente_cliente": True,
            "pendiente_interno": False,
        }
    ]
    report = generate_basic_report(projects)
    assert "pendiente cliente" in report.lower()
    assert "Proyecto B" in report


def test_generate_basic_report_includes_internal_pending():
    projects = [
        {
            "proyecto": "Proyecto C",
            "cliente": "Cliente 3",
            "riesgo": "Medio",
            "estado_proyecto": "Bloqueado",
            "pendiente_cliente": False,
            "pendiente_interno": True,
        }
    ]
    report = generate_basic_report(projects)
    assert "pendiente interno" in report.lower()
    assert "Proyecto C" in report
