from flask import Flask, jsonify, request

app = Flask(__name__)

users = {"admin": "admin"}
items = {}
next_id = 1


@app.before_request
def check_auth():
    auth = request.authorization
    if auth and auth.type.lower() == "basic" and users.get(auth.username) == auth.password:
        return

    return jsonify({"error": "Потрібна авторизація"}), 401, {
        "WWW-Authenticate": 'Basic realm="Catalog"'
    }


def read_item():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, "Передайте товар у форматі JSON"

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return None, "Вкажіть назву товару"

    price = data.get("price")
    if type(price) not in (int, float) or not 0 <= price < float("inf"):
        return None, "Вкажіть правильну ціну"

    amount = data.get("amount", 0)
    if type(amount) is not int or amount < 0:
        return None, "Вкажіть правильну кількість товару"

    return {"name": name.strip(), "amount": amount, "price": price}, None


@app.get("/items")
def get_items():
    return jsonify(list(items.values()))


@app.post("/items")
def create_item():
    global next_id

    data, error = read_item()
    if error:
        return jsonify({"error": error}), 400

    item = {"id": next_id, **data}
    items[next_id] = item
    next_id += 1
    return jsonify(item), 201


@app.get("/items/<int:item_id>")
def get_item(item_id):
    if item_id not in items:
        return jsonify({"error": "Товар не знайдено"}), 404

    return jsonify(items[item_id])


@app.put("/items/<int:item_id>")
def update_item(item_id):
    if item_id not in items:
        return jsonify({"error": "Товар не знайдено"}), 404

    data, error = read_item()
    if error:
        return jsonify({"error": error}), 400

    items[item_id] = {"id": item_id, **data}
    return jsonify(items[item_id])


@app.delete("/items/<int:item_id>")
def delete_item(item_id):
    if item_id not in items:
        return jsonify({"error": "Товар не знайдено"}), 404

    del items[item_id]
    return jsonify({"message": "Товар видалено"})


if __name__ == "__main__":
    app.run(debug=True)
