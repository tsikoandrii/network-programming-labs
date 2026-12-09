import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone

from flask import Flask, request

app = Flask(__name__)


@dataclass
class Bid:
    name: str
    message: str
    ip: str
    date: str


@app.post("/bids")
def save_bid():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"error": "Очікується JSON-об’єкт"}, 400

    name = data.get("name")
    message = data.get("message")

    if not isinstance(name, str) or not name.strip():
        return {"error": "Вкажіть ім’я"}, 400

    if not isinstance(message, str) or not message.strip():
        return {"error": "Вкажіть повідомлення"}, 400

    bid = Bid(
        name=name.strip(),
        message=message.strip(),
        ip=request.remote_addr or "",
        date=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )

    conn = sqlite3.connect("bids.db")
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bid_requests (
                name TEXT NOT NULL,
                message TEXT NOT NULL,
                ip TEXT NOT NULL,
                date TEXT NOT NULL
            )
        """)
        conn.execute(
            "INSERT INTO bid_requests (name, message, ip, date) VALUES (?, ?, ?, ?)",
            (bid.name, bid.message, bid.ip, bid.date),
        )
        conn.commit()
    finally:
        conn.close()

    return "Збережено", 201