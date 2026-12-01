from fastapi.testclient import TestClient

from app.main import create_app


def test_device_crud_routes() -> None:
    client = TestClient(create_app())

    created = client.post(
        "/devices",
        json={"name": "router", "device_type": "router", "ip_address": "192.0.2.1"},
    )
    assert created.status_code == 201
    device = created.json()
    device_id = device["device_id"]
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
        json={"name": "router", "device_type": "router", "ip_address": "192.0.2.1"},
    ).json()

    response = client.patch(f"/devices/{device['device_id']}", json={"name": None})

    assert response.status_code == 422


def test_create_uses_device_fields_and_default_status() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/devices",
        json={"name": "core-switch", "device_type": "switch", "ip_address": "10.0.0.2"},
    )

    assert response.status_code == 201
    device = response.json()
    assert device["name"] == "core-switch"
    assert device["device_type"] == "switch"
    assert device["ip_address"] == "10.0.0.2"
    assert device["status"] == "online"


def test_create_rejects_invalid_ipv4_address() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/devices",
        json={"name": "server", "device_type": "server", "ip_address": "2001:db8::1"},
    )

    assert response.status_code == 422