import pytest
from fastapi.testclient import TestClient

import app.database as database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    database.initialise_database()

    return TestClient(app)


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_valid_transfer(client):
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100
        }
    )

    assert response.status_code == 201
    assert response.json()["amount"] == "100.00"
    assert response.json()["fee"] == "3.00"
    assert response.json()["total"] == "103.00"
    assert response.json()["status"] == "PENDING"


def test_reject_invalid_amount(client):
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 5
        }
    )

    assert response.status_code == 422


def test_get_transfer(client):
    created = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100
        }
    )

    transfer_id = created.json()["id"]

    response = client.get(f"/transfers/{transfer_id}")

    assert response.status_code == 200
    assert response.json()["status"] == "PENDING"


def test_cancel_transfer(client):
    created = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100
        }
    )

    transfer_id = created.json()["id"]

    response = client.patch(
        f"/transfers/{transfer_id}/cancel"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_cannot_cancel_transfer_twice(client):
    created = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100
        }
    )

    transfer_id = created.json()["id"]

    client.patch(f"/transfers/{transfer_id}/cancel")

    response = client.patch(
        f"/transfers/{transfer_id}/cancel"
    )

    assert response.status_code == 409


def test_customer_transfer_history(client):
    client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": 100
        }
    )

    response = client.get(
        "/customers/1/transfers?status=PENDING"
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)

    assert all(
        transfer["status"] == "PENDING"
        for transfer in response.json()
    )