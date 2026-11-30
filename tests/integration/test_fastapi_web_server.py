from fastapi.testclient import TestClient

from callcenter.main import create_app


def test_composed_app(tmp_path):
    app = create_app(tmp_path / "test.db")
    with TestClient(app) as client:
        assert client.get("/").status_code in (200, 307)
        assert client.get("/api/CallCenter").json() == []
