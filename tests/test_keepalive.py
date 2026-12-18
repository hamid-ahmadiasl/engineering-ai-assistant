"""The keep-alive endpoint must run a query, not only read configuration."""

import logging

from app.db import ping_database


def test_keepalive_queries_sqlite(client):
    response = client.get("/api/keepalive")
    assert response.status_code == 200
    assert response.json() == {"ok": True, "database": "sqlite"}
    assert ping_database() == "sqlite"


def test_keepalive_hides_database_failures(client, monkeypatch, caplog):
    def broken():
        raise RuntimeError("postgresql://user:super-secret@db.internal/postgres")

    monkeypatch.setattr("app.main.ping_database", broken)
    with caplog.at_level(logging.ERROR):
        response = client.get("/api/keepalive")
    assert response.status_code == 503
    assert response.json() == {"ok": False}
    logged = caplog.text
    assert "super-secret" not in logged
    assert "db.internal" not in response.text
    assert "RuntimeError" in logged
