"""Zero-dependency SQLite + HTTP full-stack reference module."""
from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


class TicketStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(str(db_path), check_same_thread=False)
        with self._lock:
            self.conn.execute(
                "CREATE TABLE IF NOT EXISTS tickets ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "title TEXT NOT NULL, "
                "created_at TEXT NOT NULL)"
            )
            self.conn.commit()

    def create(self, title: str) -> dict[str, object]:
        clean = (title or "").strip()
        if not clean or len(clean) > 120:
            raise ValueError("title must be 1..120 characters.")
        ts = datetime.now(timezone.utc).isoformat()
        with self._lock:
            cur = self.conn.execute("INSERT INTO tickets (title, created_at) VALUES (?, ?)", (clean, ts))
            self.conn.commit()
            row_id = cur.lastrowid
        return {"id": row_id, "title": clean, "created_at": ts}

    def list_all(self) -> list[dict[str, object]]:
        with self._lock:
            rows = self.conn.execute("SELECT id, title, created_at FROM tickets ORDER BY id ASC").fetchall()
        return [{"id": r[0], "title": r[1], "created_at": r[2]} for r in rows]

    def close(self) -> None:
        with self._lock:
            self.conn.close()


def make_handler(store: TicketStore, static_dir: Path):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:  # noqa: A003
            return

        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/":
                body = (static_dir / "index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path == "/api/tickets":
                payload = json.dumps({"tickets": store.list_all()}, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(payload)
                return
            self.send_response(404)
            self.end_headers()

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/api/tickets":
                self.send_response(404)
                self.end_headers()
                return
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(min(length, 16384))
            try:
                data = json.loads(raw.decode("utf-8"))
                created = store.create(str(data.get("title", "")))
            except (ValueError, json.JSONDecodeError) as exc:
                err = json.dumps({"error": str(exc)}).encode("utf-8")
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(err)
                return
            out = json.dumps(created, ensure_ascii=False).encode("utf-8")
            self.send_response(201)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(out)

    return Handler


def start_server(db_path: Path, static_dir: Path, port: int = 0) -> tuple[HTTPServer, TicketStore]:
    store = TicketStore(db_path)
    srv = HTTPServer(("127.0.0.1", port), make_handler(store, static_dir))
    return srv, store
