from types import SimpleNamespace

import requests

from src import teams_client


def test_send_to_teams_without_webhook_does_not_fail(monkeypatch, capsys):
    monkeypatch.delenv("TEAMS_WEBHOOK_URL", raising=False)
    assert teams_client.send_to_teams("hola") is False
    captured = capsys.readouterr()
    assert "TEAMS_WEBHOOK_URL" in captured.out


def test_send_to_teams_http_error_returns_false(monkeypatch):
    monkeypatch.setenv("TEAMS_WEBHOOK_URL", "https://example.com/webhook")

    def fake_post(*args, **kwargs):
        return SimpleNamespace(ok=False, status_code=500)

    monkeypatch.setattr(requests, "post", fake_post)
    assert teams_client.send_to_teams("hola") is False


def test_send_to_teams_success_returns_true(monkeypatch):
    monkeypatch.setenv("TEAMS_WEBHOOK_URL", "https://example.com/webhook")

    def fake_post(*args, **kwargs):
        return SimpleNamespace(ok=True, status_code=200)

    monkeypatch.setattr(requests, "post", fake_post)
    assert teams_client.send_to_teams("hola") is True

