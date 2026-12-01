from fastapi.testclient import TestClient

from app.main import create_app


def test_device_crud_routes() -> None:
    client = TestClient(create_app())

    created = client.post(
        "/devices",
        json={"name": "router", "ip_address": "192.0.2.1"},
    )
    assert created.status_code == 201
    device = created.json()
    device_id = device["id"]
    assert device["name"] == "router"

    updated = client.patch(f"/devices/{device_id}", json={"name": "edge-router"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "edge-router"

    assert client.get(f"/devices/{device_id}").status_code == 200
    assert client.delete(f"/devices/{device_id}").status_code == 204
    assert client.get(f"/devices/{device_id}").status_code == 404


def test_create_requires_device_fields() -> None:
    client = TestClient(create_app())

    response = client.post("/devices", json={"name": "router"})

    assert response.status_code == 422


def test_update_rejects_null_device_fields() -> None:
    client = TestClient(create_app())
    device = client.post(
        "/devices",
        json={"name": "router", "ip_address": "192.0.2.1"},
    ).json()

    response = client.patch(f"/devices/{device['id']}", json={"name": None})

    assert response.status_code == 422