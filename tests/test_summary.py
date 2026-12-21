import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)
TEST_KEY = "summary-test-value"


@pytest.fixture
def configured_key(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", TEST_KEY)


@pytest.mark.parametrize("configured_value", [None, ""])
def test_summary_without_configuration_is_unavailable(monkeypatch, configured_value):
    if configured_value is None:
        monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    else:
        monkeypatch.setenv("INTERNAL_API_KEY", configured_value)

    response = client.get("/summary", headers={"X-Internal-Key": TEST_KEY})

    assert response.status_code == 503


def test_summary_without_key_is_rejected(configured_key):
    assert client.get("/summary").status_code == 401


@pytest.mark.parametrize("invalid_key", ["wrong-key", "café"])
def test_summary_with_invalid_key_is_rejected(configured_key, invalid_key):
    response = client.get("/summary", headers=[(b"X-Internal-Key", invalid_key.encode("latin-1"))])

    assert response.status_code == 401


def test_summary_lists_items(configured_key):
    storage.clear()
    client.post("/items", json={"title": "Перший запис"})

    response = client.get("/summary", headers={"X-Internal-Key": TEST_KEY})

    assert response.status_code == 200
    assert "Записів: 1" in response.text
    assert "Перший запис" in response.text


def test_summary_rejects_previous_key_after_rotation(configured_key, monkeypatch):
    replacement = "replacement-summary-test-value"
    monkeypatch.setenv("INTERNAL_API_KEY", replacement)

    assert client.get("/summary", headers={"X-Internal-Key": TEST_KEY}).status_code == 401
    assert client.get("/summary", headers={"X-Internal-Key": replacement}).status_code == 200
