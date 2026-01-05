
from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)


def test_full_stream_lifecycle():
    resp = client.post("/streams")
    assert resp.status_code == 200
    stream_id = resp.json()["stream_id"]

    resp = client.post(f"/streams/{stream_id}/chunks", json={"text": "Hello wor"})
    assert resp.status_code == 200
    resp = client.post(f"/streams/{stream_id}/chunks", json={"text": "ld again"})
    assert resp.status_code == 200

    resp = client.get(f"/streams/{stream_id}/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert data["word_count"] >= 2

    resp = client.delete(f"/streams/{stream_id}")
    assert resp.status_code == 200

    resp = client.get(f"/streams/{stream_id}/stats")
    assert resp.status_code == 404
