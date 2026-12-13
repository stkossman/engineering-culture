from datetime import UTC, datetime

from fastapi.testclient import TestClient

from app.main import app
from app.models import ItemCreate, ItemStatus
from app.storage import storage

client = TestClient(app)


def test_unknown_status_returns_validation_detail():
    response = client.get("/items", params={"status": "cancelled"})

    assert response.status_code == 422
    assert any(error["loc"] == ["query", "status"] for error in response.json()["detail"])


def test_status_filter_combines_with_both_sort_directions():
    storage.clear()
    older = storage.add(ItemCreate(title="Майстерня", status=ItemStatus.done))
    storage.add(ItemCreate(title="Анонс"))
    newer = storage.add(ItemCreate(title="Виставка", status=ItemStatus.done))
    # Set distinct timestamps so the test does not depend on the clock's resolution.
    older.created_at = datetime(2026, 1, 1, tzinfo=UTC)
    newer.created_at = datetime(2026, 1, 2, tzinfo=UTC)

    ascending = client.get("/items", params={"status": "done", "sort": "created_at"})
    descending = client.get("/items", params={"status": "done", "sort": "-created_at"})

    assert ascending.status_code == descending.status_code == 200
    assert [item["id"] for item in ascending.json()] == [older.id, newer.id]
    assert [item["id"] for item in descending.json()] == [newer.id, older.id]
