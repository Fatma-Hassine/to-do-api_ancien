"""Tests : modifier et supprimer des tâches, état de santé."""

import pytest
from fastapi.testclient import TestClient

from app.main import app, tasks

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_tasks():
    """Vide la liste avant chaque test, pour des tests indépendants."""
    tasks.clear()


@pytest.fixture
def task():
    """Crée une tâche à modifier ou à supprimer."""
    return client.post("/tasks", json={"title": "Réviser Docker"}).json()


def test_update_task(task):
    new_data = {"title": "Réviser Kubernetes", "done": True}
    response = client.put(f"/tasks/{task['id']}", json=new_data)
    assert response.status_code == 200
    assert response.json() == {"id": task["id"], **new_data}
    assert client.get(f"/tasks/{task['id']}").json() == response.json()


@pytest.mark.parametrize("payload", [{}, {"title": ""}, {"title": "x" * 101}])
def test_update_task_rejects_invalid_title(task, payload):
    response = client.put(f"/tasks/{task['id']}", json=payload)
    assert response.status_code == 422
    assert client.get(f"/tasks/{task['id']}").json() == task


def test_update_unknown_task_returns_404():
    response = client.put("/tasks/999999", json={"title": "A"})
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}
    assert tasks == {}


def test_delete_task(task):
    other = client.post("/tasks", json={"title": "B"}).json()
    response = client.delete(f"/tasks/{task['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/tasks/{task['id']}").status_code == 404
    assert client.get("/tasks").json() == [other]


def test_delete_unknown_task_returns_404():
    response = client.delete("/tasks/999999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
