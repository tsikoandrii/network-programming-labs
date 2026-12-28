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
    assert response.json == {"result": 3.0}


def test_divide_by_zero(client):
    response = client.get("/api/divide?a=10&b=0")
    assert response.status_code == 400
    assert response.json == {"error": "Ділення на нуль"}


@pytest.mark.parametrize("query", ["", "a=4", "a=x&b=2"])
def test_divide_invalid_input(client, query):
    response = client.get("/api/divide", query_string=query)
    assert response.status_code == 400
    assert response.json == {"error": "Параметри a і b мають бути числами"}


def test_stats_requires_values(client):
    response = client.get("/api/stats")
    assert response.status_code == 400
    assert response.json == {"error": "Немає значень"}


def test_stats_rejects_invalid_value(client):
    response = client.get("/api/stats?v=2&v=x")
    assert response.status_code == 400
    assert response.json == {"error": "Значення v мають бути числами"}


def test_stats_single_value(client):
    response = client.get("/api/stats?v=4")
    assert response.status_code == 200
    assert response.json == {"count": 1, "mean": 4, "min": 4, "max": 4, "variance": 0}


def test_stats_multiple_values(client):
    response = client.get("/api/stats?v=2&v=4&v=6")
    assert response.status_code == 200
    assert response.json == {"count": 3, "mean": 4, "min": 2, "max": 6, "variance": 4}
