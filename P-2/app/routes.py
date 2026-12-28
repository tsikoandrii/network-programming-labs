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
