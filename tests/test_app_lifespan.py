from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from fastapi_todos.main import app
from fastapi_todos.todos.db import TodoDB


@pytest.fixture
def db_file(tmp_path: Path) -> Path:
    return tmp_path / "todos.sqlite3"


def test_health_reports_ok(db_file: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("fastapi_todos.todos.routers.db", TodoDB(db_path=str(db_file)))

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_todo_created_via_the_app_reaches_the_configured_db(
    db_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    database = TodoDB(db_path=str(db_file))
    monkeypatch.setattr("fastapi_todos.todos.routers.db", database)

    with TestClient(app) as client:
        created = client.post("/todos/", json={"name": "via app"})

    assert created.status_code == 201
    assert created.json()["name"] == "via app"
    assert TodoDB(db_file).find_todo(1).name == "via app"
