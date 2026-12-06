"""Integration tests for MENA Full-Stack SQLite Blueprint (T-FS-001, T-FS-002)."""
import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from app import TicketStore, start_server  # noqa: E402


class FullstackTests(unittest.TestCase):
    def test_t_fs_001_sqlite_store_and_validation(self):
        # Test ID: T-FS-001 (FR-001)
        with tempfile.TemporaryDirectory() as tmp:
            store = TicketStore(Path(tmp) / "test.db")
            try:
                created = store.create("تذكرة دعم فني")
                self.assertEqual(created["id"], 1)
                self.assertEqual(len(store.list_all()), 1)
                with self.assertRaises(ValueError):
                    store.create("")
            finally:
                store.close()

    def test_t_fs_002_http_api_and_rtl_frontend(self):
        # Test ID: T-FS-002 (FR-002)
        with tempfile.TemporaryDirectory() as tmp:
            srv, store = start_server(Path(tmp) / "web.db", ROOT / "static", port=0)
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                base = f"http://127.0.0.1:{srv.server_port}"
                opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                with opener.open(base + "/", timeout=5) as r0:
                    html_text = r0.read().decode("utf-8")
                self.assertIn('dir="rtl"', html_text)
                req = urllib.request.Request(
                    base + "/api/tickets",
                    data=json.dumps({"title": "RTL Check"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with opener.open(req, timeout=5) as resp:
                    self.assertEqual(resp.status, 201)
                with opener.open(base + "/api/tickets", timeout=5) as r1:
                    data = json.loads(r1.read().decode("utf-8"))
                self.assertEqual(data["tickets"][0]["title"], "RTL Check")
            finally:
                srv.shutdown()
                srv.server_close()
                store.close()


if __name__ == "__main__":
    unittest.main()
