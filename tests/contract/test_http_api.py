from datetime import datetime

from fastapi.testclient import TestClient

from callcenter.call import Call
from callcenter.call_center_controller import CallCenterController
from callcenter.call_center_web_view import CallCenterWebView
from callcenter.client import Client
from callcenter.operator import Operator
from callcenter.fastapi_web_server import FastAPIWebServer
from callcenter.telephony_service import TelephonyService


def test_root_and_static_assets(client):
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/index.html"
    assert client.get("/index.html").status_code == 200
    assert client.get("/script.js").status_code == 200
    assert client.get("/style.css").status_code == 200


def test_get_empty(client):
    response = client.get("/api/CallCenter")
    assert response.status_code == 200
    assert response.json() == []


def test_post_success_and_get(client):
    response = client.post("/api/CallCenter", json={
        "recordingId": "R1",
        "duration": 30,
        "createdAt": "2026-11-29T12:00:00",
    })
    assert response.status_code == 201
    assert response.json() == {"message": "Запис успішно додано."}
    assert client.get("/api/CallCenter").json()[0]["recordingId"] == "R1"


def test_post_validation_duplicate_and_malformed_json(client):
    response = client.post("/api/CallCenter", json={"recordingId": " ", "duration": 1, "createdAt": "2026-11-29T12:00:00"})
    assert response.status_code == 400
    assert response.json()["message"] == "Ідентифікатор запису є обов'язковим."

    payload = {"recordingId": "R1", "duration": 30, "createdAt": "2026-11-29T12:00:00"}
    assert client.post("/api/CallCenter", json=payload).status_code == 201
    duplicate = client.post("/api/CallCenter", json=payload)
    assert duplicate.status_code == 409
    assert duplicate.json()["message"] == "Запис із таким recordingId вже існує."

    malformed = client.post(
        "/api/CallCenter",
        content="{",
        headers={"content-type": "application/json"},
    )
    assert malformed.status_code == 400
    assert malformed.json() == {"message": "Некоректне JSON-повідомлення."}


def test_put_and_delete(client):
    payload = {"recordingId": "R1", "duration": 30, "createdAt": "2026-11-29T12:00:00"}
    assert client.post("/api/CallCenter", json=payload).status_code == 201

    updated = client.put("/api/CallCenter/R1", json={
        "recordingId": "R1",
        "duration": 45,
        "createdAt": "2026-11-29T13:00:00",
    })
    assert updated.status_code == 200
    assert updated.json() == {"message": "Запис успішно виправлено."}

    missing = client.put("/api/CallCenter/R2", json={
        "recordingId": "R2",
        "duration": 45,
        "createdAt": "2026-11-29T13:00:00",
    })
    assert missing.status_code == 404
    assert missing.json() == {"message": "Запис не знайдено."}

    deleted = client.delete("/api/CallCenter/R1")
    assert deleted.status_code == 200
    assert deleted.json() == {"message": "Запис успішно видалено."}

    missing_delete = client.delete("/api/CallCenter/R1")
    assert missing_delete.status_code == 404


def test_put_validation_and_missing_recording(client):
    mismatch = client.put(
        "/api/CallCenter/R1",
        json={"recordingId": "R2", "duration": 30, "createdAt": "2026-11-29T12:00:00"},
    )
    assert mismatch.status_code == 404
    assert mismatch.json() == {"message": "Запис не знайдено."}

    client.post("/api/CallCenter", json={
        "recordingId": "R1",
        "duration": 30,
        "createdAt": "2026-11-29T12:00:00",
    })
    mismatch = client.put(
        "/api/CallCenter/R1",
        json={"recordingId": "R2", "duration": 30, "createdAt": "2026-11-29T12:00:00"},
    )
    assert mismatch.status_code == 400
    assert mismatch.json() == {"message": "Ідентифікатор запису в тілі й адресі має збігатися."}


def test_post_put_delete_forbidden_state(tmp_path):
    class Store:
        def __init__(self):
            self.items = {}

        def find_all(self):
            return list(self.items.values())

        def find_by_id(self, recording_id):
            return self.items.get(recording_id)

        def insert(self, recording):
            self.items[recording.recording_id] = recording

        def update(self, recording):
            self.items[recording.recording_id] = recording

        def delete(self, recording_id):
            return self.items.pop(recording_id, None) is not None

        def save(self, recording):
            self.insert(recording)

    store = Store()
    call = Call(
        "callcenter",
        Client("Клієнт"),
        Operator("Оператор", available=False),
        TelephonyService(available=True),
        store,
    )
    server = FastAPIWebServer(CallCenterController(call), CallCenterWebView())
    forbidden_message = {"message": "Зміну записів заборонено поточним станом дзвінка."}

    with TestClient(server.app) as forbidden_client:
        post = forbidden_client.post("/api/CallCenter", json={
            "recordingId": "R1",
            "duration": 30,
            "createdAt": "2026-11-29T12:00:00",
        })
        assert post.status_code == 409
        assert post.json() == forbidden_message

        put = forbidden_client.put("/api/CallCenter/R1", json={
            "recordingId": "R1",
            "duration": 45,
            "createdAt": "2026-11-29T13:00:00",
        })
        assert put.status_code == 404
        assert put.json() == {"message": "Запис не знайдено."}

        delete = forbidden_client.delete("/api/CallCenter/R1")
        assert delete.status_code == 404
        assert delete.json() == {"message": "Запис не знайдено."}


def test_storage_failures_contract(tmp_path):
    class FailingStore:
        def find_all(self):
            raise RuntimeError("storage failure")

        def find_by_id(self, recording_id):
            if recording_id == "R1":
                from callcenter.call_recording import CallRecording
                return CallRecording("R1", 30, "2026-11-29T12:00:00")
            return None

        def insert(self, recording):
            raise RuntimeError("storage failure")

        def update(self, recording):
            raise RuntimeError("storage failure")

        def delete(self, recording_id):
            raise RuntimeError("storage failure")

        def save(self, recording):
            self.insert(recording)

    call = Call(
        "callcenter",
        Client("Клієнт"),
        Operator("Оператор", available=True),
        TelephonyService(available=True),
        FailingStore(),
    )
    server = FastAPIWebServer(CallCenterController(call), CallCenterWebView())

    with TestClient(server.app) as failing_client:
        get = failing_client.get("/api/CallCenter")
        assert get.status_code == 500
        assert get.json() == {"message": "Не вдалося прочитати записи зі сховища."}

        payload = {"recordingId": "R2", "duration": 30, "createdAt": "2026-11-29T12:00:00"}
        post = failing_client.post("/api/CallCenter", json=payload)
        assert post.status_code == 500
        assert post.json() == {"message": "Не вдалося зберегти запис через помилку сховища."}

        put_payload = {"recordingId": "R1", "duration": 30, "createdAt": "2026-11-29T12:00:00"}
        put = failing_client.put("/api/CallCenter/R1", json=put_payload)
        assert put.status_code == 500
        assert put.json() == {"message": "Не вдалося оновити запис через помилку сховища."}

        delete = failing_client.delete("/api/CallCenter/R1")
        assert delete.status_code == 500
        assert delete.json() == {"message": "Не вдалося видалити запис через помилку сховища."}
