"""
Unit Tests for the Task Manager Application
===========================================
These tests are run automatically by the GitHub Actions CI/CD pipeline.
If any test fails, deployment is blocked – this is the core idea of CI.

Run locally with:
    pytest tests/ -v
"""

import pytest
import sys
import os

# Add the parent directory to the path so the test can import 'app'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.app import app, db, Task


@pytest.fixture
def client():
    """
    Create a test client for the Flask app.
    Uses an in-memory SQLite DB so each test starts fresh and is isolated.
    """
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    with app.app_context():
        db.create_all()
        with app.test_client() as client:
            yield client
        db.session.remove()
        db.drop_all()


# ---------------------------------------------------------------------------
# Health check tests
# ---------------------------------------------------------------------------
def test_health_check(client):
    """The /health endpoint must return 200 and a 'healthy' status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


# ---------------------------------------------------------------------------
# Home page tests
# ---------------------------------------------------------------------------
def test_home_page_loads(client):
    """The home page should load successfully."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Task Manager" in response.data


# ---------------------------------------------------------------------------
# REST API tests – Create
# ---------------------------------------------------------------------------
def test_create_task_success(client):
    """A valid POST should create a task and return it."""
    response = client.post(
        "/api/tasks",
        json={"title": "Study CI/CD", "description": "Read about pipelines"}
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "Study CI/CD"
    assert data["completed"] is False
    assert data["id"] is not None


def test_create_task_missing_title(client):
    """A POST without a title should fail with 400."""
    response = client.post("/api/tasks", json={})
    assert response.status_code == 400


def test_create_task_empty_title(client):
    """A POST with an empty title should also fail with 400."""
    response = client.post("/api/tasks", json={"title": "   "})
    assert response.status_code == 400


# ---------------------------------------------------------------------------
# REST API tests – Read
# ---------------------------------------------------------------------------
def test_get_all_tasks_empty(client):
    """GET /api/tasks must return an empty list initially."""
    response = client.get("/api/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_all_tasks_after_creation(client):
    """GET /api/tasks should include any task we have created."""
    client.post("/api/tasks", json={"title": "Task 1"})
    client.post("/api/tasks", json={"title": "Task 2"})
    response = client.get("/api/tasks")
    data = response.get_json()
    assert len(data) == 2


def test_get_single_task(client):
    """GET /api/tasks/<id> must return the matching task."""
    create = client.post("/api/tasks", json={"title": "Single"}).get_json()
    response = client.get(f"/api/tasks/{create['id']}")
    assert response.status_code == 200
    assert response.get_json()["title"] == "Single"


def test_get_nonexistent_task(client):
    """Requesting an unknown ID should return 404."""
    response = client.get("/api/tasks/9999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# REST API tests – Update
# ---------------------------------------------------------------------------
def test_update_task(client):
    """PUT must update fields like 'completed'."""
    create = client.post("/api/tasks", json={"title": "Old"}).get_json()
    response = client.put(
        f"/api/tasks/{create['id']}",
        json={"completed": True, "title": "New"}
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["completed"] is True
    assert data["title"] == "New"


def test_update_nonexistent_task(client):
    """Updating an unknown ID returns 404."""
    response = client.put("/api/tasks/9999", json={"title": "X"})
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# REST API tests – Delete
# ---------------------------------------------------------------------------
def test_delete_task(client):
    """DELETE must remove the task and 404 on subsequent fetch."""
    create = client.post("/api/tasks", json={"title": "Delete me"}).get_json()
    response = client.delete(f"/api/tasks/{create['id']}")
    assert response.status_code == 200

    # Verify the task is gone
    follow_up = client.get(f"/api/tasks/{create['id']}")
    assert follow_up.status_code == 404


def test_delete_nonexistent_task(client):
    """Deleting an unknown ID returns 404."""
    response = client.delete("/api/tasks/9999")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# Database model tests
# ---------------------------------------------------------------------------
def test_task_to_dict(client):
    """Task.to_dict() should produce a properly formatted dictionary."""
    with app.app_context():
        task = Task(title="Sample", description="Test desc")
        db.session.add(task)
        db.session.commit()

        d = task.to_dict()
        assert d["title"] == "Sample"
        assert d["description"] == "Test desc"
        assert d["completed"] is False
        assert "created_at" in d
