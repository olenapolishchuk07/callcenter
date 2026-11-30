from datetime import datetime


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
