from datetime import date

from src.risk import suggest_risk


def test_overdue_project_not_terminated_is_critical():
    project = {"estado": "En curso", "fecha_entrega": "2000-01-01"}
    assert suggest_risk(project, today=date(2026, 6, 6)) == "Crítico"


def test_project_due_within_7_days_is_high():
    project = {"estado": "En curso", "fecha_entrega": "2026-06-10"}
    assert suggest_risk(project, today=date(2026, 6, 6), days_threshold=7) == "Alto"


def test_client_pending_can_be_high():
    project = {
        "estado": "Levantamiento",
        "fecha_entrega": "2026-07-01",
        "pendiente_cliente": True,
    }
    assert suggest_risk(project, today=date(2026, 6, 6)) == "Alto"


def test_clean_project_is_low():
    project = {"estado": "En curso", "fecha_entrega": "2026-12-31"}
    assert suggest_risk(project, today=date(2026, 6, 6)) == "Bajo"

