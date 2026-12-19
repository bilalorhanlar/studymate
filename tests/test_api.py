import logging

from app import database


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_tasks_starts_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_create_task(client):
    response = client.post(
        "/tasks", json={"title": "Prepare final project", "due_date": "2026-12-20"}
    )
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "Prepare final project"
    assert body["due_date"] == "2026-12-20"
    assert body["completed"] is False
    assert body["created_at"]


def test_created_task_appears_in_list(client):
    client.post("/tasks", json={"title": "Later", "due_date": "2027-01-10"})
    client.post("/tasks", json={"title": "Sooner", "due_date": "2026-12-25"})

    titles = [t["title"] for t in client.get("/tasks").json()]
    assert titles == ["Sooner", "Later"]  # ordered by due date


def test_mark_task_completed_and_back(client):
    task_id = client.post("/tasks", json={"title": "Lab", "due_date": "2026-12-22"}).json()["id"]

    done = client.patch("/tasks/%d" % task_id, json={"completed": True})
    assert done.status_code == 200
    assert done.json()["completed"] is True

    undone = client.patch("/tasks/%d" % task_id, json={"completed": False})
    assert undone.json()["completed"] is False


def test_update_missing_task_returns_404(client, caplog):
    with caplog.at_level(logging.WARNING, logger="studymate"):
        response = client.patch("/tasks/999", json={"completed": True})
    assert response.status_code == 404
    assert "Task not found id=999" in caplog.text


def test_create_task_without_title_returns_422(client):
    response = client.post("/tasks", json={"due_date": "2026-12-20"})
    assert response.status_code == 422


def test_create_task_with_blank_title_returns_422(client):
    response = client.post("/tasks", json={"title": "   ", "due_date": "2026-12-20"})
    assert response.status_code == 422


def test_create_task_with_bad_date_returns_422(client):
    response = client.post("/tasks", json={"title": "X", "due_date": "next friday"})
    assert response.status_code == 422


def test_unexpected_error_returns_generic_500(client, monkeypatch, caplog):
    def boom(conn):
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(database, "list_tasks", boom)
    with caplog.at_level(logging.ERROR, logger="studymate"):
        response = client.get("/tasks")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "secret internal detail" not in response.text
    assert "Unexpected error on GET /tasks" in caplog.text


def test_metrics_endpoint_exposes_request_metrics(client):
    client.get("/health")
    client.patch("/tasks/12345", json={"completed": True})

    response = client.get("/metrics")
    assert response.status_code == 200
    text = response.text
    assert "http_requests_total" in text
    assert "http_request_duration_seconds" in text
    assert 'path="/health"' in text
    # IDs must not leak into labels; the route template is used instead.
    assert 'path="/tasks/{task_id}"' in text
    assert 'path="/tasks/12345"' not in text


def test_unknown_http_methods_do_not_create_new_metric_labels(client):
    client.request("FOOBAR", "/health")

    text = client.get("/metrics").text
    assert 'method="FOOBAR"' not in text
    assert 'method="OTHER"' in text
