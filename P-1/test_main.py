import pytest

import main


AUTH = ("admin", "admin")


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "items", {})
    monkeypatch.setattr(main, "next_id", 1)
    return main.app.test_client()


@pytest.fixture
def item(client):
    product = {"id": 1, "name": "Зошит", "amount": 5, "price": 12.5}
    main.items[1] = product.copy()
    main.next_id = 2
    return product


@pytest.mark.parametrize("auth", [None, ("admin", "wrong")])
def test_check_auth_rejects_unauthorized_request(client, auth):
    response = client.get("/items", auth=auth)
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == 'Basic realm="Catalog"'


def test_check_auth_accepts_valid_credentials(client):
    assert client.get("/items", auth=AUTH).status_code == 200


def test_read_item_normalizes_name_and_defaults_amount():
    with main.app.test_request_context(json={"name": "  Олівець  ", "price": 0}):
        product, error = main.read_item()
    assert error is None
    assert product == {"name": "Олівець", "price": 0, "amount": 0}


@pytest.mark.parametrize(("payload", "expected_error"), [
    ([], "Передайте товар у форматі JSON"),
    ({"name": " ", "price": 10}, "Вкажіть назву товару"),
    ({"name": "Зошит", "price": -1}, "Вкажіть правильну ціну"),
    ({"name": "Зошит", "price": True}, "Вкажіть правильну ціну"),
    ({"name": "Зошит", "price": 10, "amount": 1.5}, "Вкажіть правильну кількість товару"),
])
def test_read_item_rejects_invalid_data(payload, expected_error):
    with main.app.test_request_context(json=payload):
        assert main.read_item() == (None, expected_error)


def test_get_items_empty(client):
    response = client.get("/items", auth=AUTH)
    assert response.status_code == 200
    assert response.json == []


def test_get_items_lists_catalog(client, item):
    response = client.get("/items", auth=AUTH)
    assert response.status_code == 200
    assert response.json == [item]


def test_create_item_assigns_next_id_and_saves_product(client, item):
    data = {"name": "Папір", "amount": 10, "price": 20}
    response = client.post("/items", json=data, auth=AUTH)
    expected = {"id": 2, **data}
    assert response.status_code == 201
    assert response.json == expected
    assert main.items == {1: item, 2: expected}
    assert main.next_id == 3


def test_create_item_rejects_invalid_product(client):
    response = client.post("/items", json={"name": "Папір"}, auth=AUTH)
    assert response.status_code == 400
    assert response.json == {"error": "Вкажіть правильну ціну"}
    assert main.items == {}
    assert main.next_id == 1


def test_get_item_returns_product(client, item):
    response = client.get("/items/1", auth=AUTH)
    assert response.status_code == 200
    assert response.json == item


def test_get_item_missing(client):
    response = client.get("/items/99", auth=AUTH)
    assert response.status_code == 404
    assert response.json == {"error": "Товар не знайдено"}


def test_update_item_replaces_product(client, item):
    data = {"name": "Альбом", "amount": 2, "price": 35}
    response = client.put("/items/1", json=data, auth=AUTH)
    expected = {"id": item["id"], **data}
    assert response.status_code == 200
    assert response.json == expected
    assert main.items[1] == expected


def test_update_item_rejects_invalid_change(client, item):
    response = client.put("/items/1", json={**item, "amount": -1}, auth=AUTH)
    assert response.status_code == 400
    assert response.json == {"error": "Вкажіть правильну кількість товару"}
    assert main.items[1] == item


def test_update_item_missing(client):
    response = client.put("/items/99", json={"name": "Папір", "price": 20}, auth=AUTH)
    assert response.status_code == 404
    assert main.items == {}


def test_delete_item_removes_product(client, item):
    response = client.delete("/items/1", auth=AUTH)
    assert response.status_code == 200
    assert response.json == {"message": "Товар видалено"}
    assert item["id"] not in main.items


def test_delete_item_missing_preserves_catalog(client, item):
    response = client.delete("/items/99", auth=AUTH)
    assert response.status_code == 404
    assert response.json == {"error": "Товар не знайдено"}
    assert main.items == {1: item}
