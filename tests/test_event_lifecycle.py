from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_invalid_creation_does_not_add_event():
    storage.clear()
    response = client.post("/items", json={"title": "я" * 201})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_updated_event_moves_between_status_lists():
    storage.clear()
    created = client.post("/items", json={"title": "Виставка"}).json()
    path = f"/items/{created['id']}"

    response = client.patch(path, json={"status": "done"})

    assert response.status_code == 200
    assert client.get("/items?status=new").json() == []
    assert client.get("/items?status=done").json() == [created | {"status": "done"}]
