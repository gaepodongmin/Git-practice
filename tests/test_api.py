import pytest
from fastapi.testclient import TestClient

from orderlab.api import create_app


@pytest.fixture
def client():
    return TestClient(create_app())


@pytest.fixture
def client_with_order(client):
    client.post("/orders", json={"price": 10000, "quantity": 2})
    return client


# 201 / 200: normal flow
def test_create_and_get(client):
    r = client.post("/orders", json={"price": 10000, "quantity": 2})
    assert r.status_code == 201
    assert r.json() == {"id": 1, "subtotal": 20000}

    g = client.get("/orders/1")
    assert g.status_code == 200
    assert g.json() == {"id": 1, "subtotal": 20000}


def test_order_ids_increase(client_with_order):
    r = client_with_order.post("/orders", json={"price": 5000, "quantity": 3})
    assert r.json() == {"id": 2, "subtotal": 15000}


def test_zero_price_allowed(client):
    r = client.post("/orders", json={"price": 0, "quantity": 1})
    assert r.status_code == 201
    assert r.json()["subtotal"] == 0


# 422: validation errors
@pytest.mark.parametrize(
    "payload",
    [
        {"price": 100, "quantity": 0},  # quantity must be > 0
        {"price": -1, "quantity": 1},  # price must be >= 0
        {"price": 100},  # missing quantity
        {"price": "abc", "quantity": 1},  # not a number
    ],
)
def test_invalid_order(client, payload):
    response = client.post("/orders", json=payload)
    assert response.status_code == 422


# 404: unknown resource
def test_not_found(client):
    response = client.get("/orders/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}


# state isolation: each test gets a fresh app
def test_state_is_isolated(client):
    assert client.get("/orders/1").status_code == 404
