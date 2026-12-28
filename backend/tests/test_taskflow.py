import os
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_taskflow.db"
os.environ["SECRET_KEY"] = "test-secret-key-12345"

from app.database.session import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def _register_and_headers(client: TestClient, email: str, name: str = "Test User"):
    resp = client.post(
        "/api/auth/register",
        json={"email": email, "password": "Password123!", "full_name": name},
    )
    assert resp.status_code == 201
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, resp.json()["user"]


def test_health_check(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"


def test_auth_register_login_and_me(client: TestClient):
    headers, user = _register_and_headers(client, "alice@example.com", "Alice Smith")
    assert user["email"] == "alice@example.com"

    me_resp = client.get("/api/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["full_name"] == "Alice Smith"

    login_resp = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "Password123!"},
    )
    assert login_resp.status_code == 200
    assert login_resp.json()["access_token"]

    bad_login = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    unauth = client.get("/api/tasks")
    assert unauth.status_code == 401


def test_task_crud_and_filtering(client: TestClient):
    headers, _ = _register_and_headers(client, "bob@example.com", "Bob Builder")
    today = date.today().isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()

    # Create
    t1 = client.post(
        "/api/tasks",
        headers=headers,
        json={
            "title": "Prepare FastAPI slides",
            "description": "Cover dependency injection and Pydantic.",
            "priority": "High",
            "due_date": today,
        },
    )
    assert t1.status_code == 201
    t1_id = t1.json()["id"]

    t2 = client.post(
        "/api/tasks",
        headers=headers,
        json={
            "title": "Review SQL indexes",
            "description": "Check composite index behavior.",
            "priority": "Low",
            "due_date": yesterday,
        },
    )
    assert t2.status_code == 201
    t2_id = t2.json()["id"]

    # List + filter
    all_tasks = client.get("/api/tasks", headers=headers)
    assert all_tasks.status_code == 200
    assert len(all_tasks.json()) == 2

    high_only = client.get("/api/tasks?priority=High", headers=headers)
    assert len(high_only.json()) == 1
    assert high_only.json()[0]["id"] == t1_id

    search_res = client.get("/api/tasks?search=SQL", headers=headers)
    assert len(search_res.json()) == 1
    assert search_res.json()[0]["id"] == t2_id

    overdue_res = client.get("/api/tasks?due_filter=overdue", headers=headers)
    assert len(overdue_res.json()) == 1
    assert overdue_res.json()[0]["id"] == t2_id

    # Get single
    single = client.get(f"/api/tasks/{t1_id}", headers=headers)
    assert single.status_code == 200
    assert single.json()["title"] == "Prepare FastAPI slides"

    # Update
    updated = client.put(
        f"/api/tasks/{t1_id}",
        headers=headers,
        json={"title": "Prepare FastAPI & React slides", "priority": "Medium"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Prepare FastAPI & React slides"
    assert updated.json()["priority"] == "Medium"

    # Complete toggle
    completed = client.patch(f"/api/tasks/{t1_id}/complete", headers=headers)
    assert completed.status_code == 200
    assert completed.json()["status"] == "Completed"

    # Dashboard stats
    stats = client.get("/api/dashboard/stats", headers=headers)
    assert stats.status_code == 200
    s = stats.json()
    assert s["total_tasks"] == 2
    assert s["completed_tasks"] == 1
    assert s["pending_tasks"] == 1
    assert s["overdue_tasks"] == 1

    # Delete
    deleted = client.delete(f"/api/tasks/{t2_id}", headers=headers)
    assert deleted.status_code == 200
    assert client.get(f"/api/tasks/{t2_id}", headers=headers).status_code == 404


def test_user_authorization_isolation(client: TestClient):
    headers_a, _ = _register_and_headers(client, "usera@example.com", "User A")
    headers_b, _ = _register_and_headers(client, "userb@example.com", "User B")

    created = client.post(
        "/api/tasks",
        headers=headers_a,
        json={"title": "Private User A Task", "priority": "High"},
    )
    task_id = created.json()["id"]

    # User B cannot see User A's task in list
    b_list = client.get("/api/tasks", headers=headers_b)
    assert b_list.status_code == 200
    assert len(b_list.json()) == 0

    # User B gets 403 on direct access, update, complete, delete
    assert client.get(f"/api/tasks/{task_id}", headers=headers_b).status_code == 403
    assert client.put(f"/api/tasks/{task_id}", headers=headers_b, json={"title": "Hack"}).status_code == 403
    assert client.patch(f"/api/tasks/{task_id}/complete", headers=headers_b).status_code == 403
    assert client.delete(f"/api/tasks/{task_id}", headers=headers_b).status_code == 403


def test_ai_assistant_endpoints(client: TestClient):
    headers, _ = _register_and_headers(client, "aiuser@example.com", "AI User")
    client.post(
        "/api/tasks",
        headers=headers,
        json={"title": "Finish unit tests", "priority": "High"},
    )

    breakdown = client.post(
        "/api/ai/breakdown",
        headers=headers,
        json={"goal": "I need to prepare for my full-stack developer interview."},
    )
    assert breakdown.status_code == 200
    b_data = breakdown.json()
    assert b_data["mode"] in ("demo", "openai")
    assert len(b_data["subtasks"]) >= 4

    summary = client.post(
        "/api/ai/summarize",
        headers=headers,
        json={"include_completed": False},
    )
    assert summary.status_code == 200
    s_data = summary.json()
    assert s_data["total_analyzed"] == 1
    assert len(s_data["priority_recommendations"]) >= 1
