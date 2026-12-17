import pytest
from fastapi.testclient import TestClient
from app import app


@pytest.fixture(autouse=True)
def setup_test_db(tmp_path, monkeypatch):
    """Give every test its own fresh database using tmp_path and monkeypatch."""
    db_file = tmp_path / "test_todos.db"
    monkeypatch.setenv("DB_PATH", str(db_file))
    return db_file


@pytest.fixture
def client():
    return TestClient(app)


def test_index_returns_html(client, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<h1>Todo App</h1>" in response.text


def test_create_todo(client):
    response = client.post(
        "/todos",
        json={"title": "Test Todo", "description": "A test todo"},
    )
    assert response.status_code == 201
    todo = response.json()
    assert todo["id"] is not None
    assert todo["title"] == "Test Todo"
    assert todo["description"] == "A test todo"
    assert todo["completed"] is False


def test_list_todos(client):
    # Verify initially empty
    response = client.get("/todos")
    assert response.status_code == 200
    assert response.json() == []

    # Create a todo
    client.post("/todos", json={"title": "First Todo"})
    response = client.get("/todos")
    assert response.status_code == 200
    todos = response.json()
    assert len(todos) == 1
    assert todos[0]["title"] == "First Todo"


def test_get_todo(client):
    create_resp = client.post("/todos", json={"title": "Get Test Todo", "description": "desc"})
    todo_id = create_resp.json()["id"]

    response = client.get(f"/todos/{todo_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["title"] == "Get Test Todo"
    assert data["description"] == "desc"
    assert data["completed"] is False


def test_get_todo_not_found(client):
    response = client.get("/todos/non-existent-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"


def test_update_todo(client):
    create_resp = client.post("/todos", json={"title": "Original Title", "description": "Original Desc"})
    todo_id = create_resp.json()["id"]

    # Partial update title and completed
    response = client.put(f"/todos/{todo_id}", json={"title": "Updated Title", "completed": True})
    assert response.status_code == 200
    updated = response.json()
    assert updated["id"] == todo_id
    assert updated["title"] == "Updated Title"
    assert updated["description"] == "Original Desc"
    assert updated["completed"] is True

    # Verify via get
    get_resp = client.get(f"/todos/{todo_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["completed"] is True


def test_update_todo_not_found(client):
    response = client.put("/todos/non-existent-id", json={"title": "Updated Title"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"


def test_delete_todo(client):
    create_resp = client.post("/todos", json={"title": "Delete Test Todo"})
    todo_id = create_resp.json()["id"]

    # Delete the todo
    response = client.delete(f"/todos/{todo_id}")
    assert response.status_code == 200
    assert response.json()["message"] == "Todo deleted successfully"

    # Verify it is gone
    response = client.get(f"/todos/{todo_id}")
    assert response.status_code == 404


def test_delete_todo_not_found(client):
    response = client.delete("/todos/non-existent-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"


def test_toggle_todo_both_directions(client):
    create_resp = client.post("/todos", json={"title": "Toggle Test Todo", "description": "toggle me"})
    todo_id = create_resp.json()["id"]
    assert create_resp.json()["completed"] is False

    # Toggle False -> True
    resp1 = client.patch(f"/todos/{todo_id}/toggle")
    assert resp1.status_code == 200
    data1 = resp1.json()
    assert data1["id"] == todo_id
    assert data1["title"] == "Toggle Test Todo"
    assert data1["description"] == "toggle me"
    assert data1["completed"] is True

    # Verify persisted in database
    get_resp1 = client.get(f"/todos/{todo_id}")
    assert get_resp1.status_code == 200
    assert get_resp1.json()["completed"] is True

    # Toggle True -> False
    resp2 = client.patch(f"/todos/{todo_id}/toggle")
    assert resp2.status_code == 200
    data2 = resp2.json()
    assert data2["id"] == todo_id
    assert data2["completed"] is False

    # Verify persisted in database
    get_resp2 = client.get(f"/todos/{todo_id}")
    assert get_resp2.status_code == 200
    assert get_resp2.json()["completed"] is False


def test_toggle_todo_not_found(client):
    response = client.patch("/todos/non-existent-id/toggle")
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"

