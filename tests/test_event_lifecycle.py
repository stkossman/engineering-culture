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


def test_create_checks_description_length_and_keeps_maximum():
    storage.clear()
    description = "ї" * 2000

    rejected = client.post("/items", json={"title": "Виставка", "description": description + "ї"})
    assert rejected.status_code == 422
    assert client.get("/items").json() == []

    created = client.post("/items", json={"title": "Виставка", "description": description})
    assert created.status_code == 201
    assert created.json()["description"] == description


def test_patch_rejects_oversized_description_without_changing_event():
    storage.clear()
    created = client.post(
        "/items", json={"title": "Виставка", "description": "Початковий опис"}
    ).json()
    path = f"/items/{created['id']}"
    description = "ї" * 2000

    rejected = client.patch(path, json={"description": description + "ї"})
    assert rejected.status_code == 422
    assert client.get(path).json() == created

    updated = client.patch(path, json={"description": description})
    assert updated.status_code == 200
    assert updated.json() == created | {"description": description}
