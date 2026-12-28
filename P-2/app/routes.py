from flask import Blueprint, request

api = Blueprint("api", __name__)


@api.get("/")
def index():
    return {"service": "calculator"}


@api.get("/health")
def health():
    return {"status": "ok"}


@api.get("/api/divide")
def divide():
    try:
        a = float(request.args["a"])
        b = float(request.args["b"])
    except (KeyError, ValueError):
        return {"error": "Параметри a і b мають бути числами"}, 400
    if b == 0:
        return {"error": "Ділення на нуль"}, 400
    return {"result": a / b}


@api.get("/api/stats")
def stats():
    try:
        values = [float(value) for value in request.args.getlist("v")]
    except ValueError:
        return {"error": "Значення v мають бути числами"}, 400
    if not values:
        return {"error": "Немає значень"}, 400
    count = len(values)
    mean = sum(values) / count
    variance = 0.0
    if count > 1:
        variance = sum((value - mean) ** 2 for value in values) / (count - 1)
    return {"count": count, "mean": mean, "min": min(values), "max": max(values), "variance": variance}
