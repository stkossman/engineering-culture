import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "Майстерня паперових ліхтарів"},
        {"description": ""},
        {"status": "done"},
    ],
)
def test_patch_updates_only_supplied_fields(changes):
    storage.clear()
    created = client.post(
        "/items", json={"title": "Майстерня", "description": "Для початківців"}
    ).json()
    path = f"/items/{created['id']}"

    updated = client.patch(path, json=changes)

    assert updated.status_code == 200
    assert updated.json() == created | changes
    assert client.get(path).json() == updated.json()


def test_patch_unknown_item_returns_not_found():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404


@pytest.mark.parametrize(
    "changes",
    [{"title": ""}, {"description": None}, {"status": "cancelled"}],
)
def test_patch_rejects_invalid_values(changes):
    storage.clear()
    created = client.post("/items", json={"title": "Майстерня"}).json()
    path = f"/items/{created['id']}"

    assert client.patch(path, json=changes).status_code == 422
    assert client.get(path).json() == created


def test_delete_removes_item_and_returns_empty_response():
    storage.clear()
    kept = client.post("/items", json={"title": "Майстерня ліхтарів"}).json()
    removed = client.post("/items", json={"title": "Зайвий анонс"}).json()

    response = client.delete(f"/items/{removed['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items").json() == [kept]


def test_repeated_delete_returns_not_found():
    storage.clear()
    created = client.post("/items", json={"title": "Зайвий анонс"}).json()
    path = f"/items/{created['id']}"

    assert client.delete(path).status_code == 204
    assert client.delete(path).status_code == 404
