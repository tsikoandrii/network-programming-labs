import pytest


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json == {"service": "calculator"}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_divide_ok(client):
    response = client.get("/api/divide?a=10&b=4")
    assert response.status_code == 200
    assert response.json == {"result": 2.5}


def test_divide_by_zero(client):
    response = client.get("/api/divide?a=10&b=0")
    assert response.status_code == 400
    assert response.json == {"error": "Ділення на нуль"}


@pytest.mark.parametrize("query", ["", "a=4", "a=x&b=2"])
def test_divide_invalid_input(client, query):
    response = client.get("/api/divide", query_string=query)
    assert response.status_code == 400
    assert response.json == {"error": "Параметри a і b мають бути числами"}
