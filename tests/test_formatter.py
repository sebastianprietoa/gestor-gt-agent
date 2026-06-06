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
            "estado": "En curso",
            "fecha_entrega": "2026-06-01",
            "pendiente_cliente": False,
            "pendiente_interno": False,
        }
    ]
    report = generate_basic_report(projects)
    assert "Proyecto A" in report
    assert "riesgo alto o crítico" in report.lower()


def test_generate_basic_report_detects_client_pending():
    projects = [
        {
            "proyecto": "Proyecto B",
            "cliente": "Cliente 2",
            "riesgo": "Bajo",
            "estado": "En curso",
            "fecha_entrega": "2026-06-01",
            "pendiente_cliente": True,
            "pendiente_interno": False,
        }
    ]
    report = generate_basic_report(projects)
    assert "pendiente cliente" in report.lower()
    assert "Proyecto B" in report


def test_generate_basic_report_detects_internal_pending():
    projects = [
        {
            "proyecto": "Proyecto C",
            "cliente": "Cliente 3",
            "riesgo": "Bajo",
            "estado": "Bloqueado",
            "fecha_entrega": "2026-06-01",
            "pendiente_cliente": False,
            "pendiente_interno": True,
        }
    ]
    report = generate_basic_report(projects)
    assert "pendiente interno" in report.lower()
    assert "Proyecto C" in report


def test_generate_basic_report_detects_overdue_and_due_soon():
    report = generate_basic_report(
        [
            {
                "proyecto": "Vencido",
                "cliente": "Cliente 4",
                "estado": "En curso",
                "fecha_entrega": "2000-01-01",
            },
            {
                "proyecto": "Próximo",
                "cliente": "Cliente 5",
                "estado": "En curso",
                "fecha_entrega": "2999-01-01",
            },
        ],
        days_threshold=365000,
    )
    assert "entrega vencida" in report.lower()
    assert "próximos a vencer" in report.lower()

