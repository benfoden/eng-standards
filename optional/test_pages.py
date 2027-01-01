from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest

PAGES = Path(__file__).resolve().parents[1] / "bin/minder-pages"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path == "/" else 404)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b'<h1>Overview</h1><button>Continue</button>')

    def log_message(self, *_):
        pass


class Browser(unittest.TestCase):
    def test_local_pages(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server, tempfile.TemporaryDirectory() as tmp:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            self.addCleanup(server.shutdown)
            data = {"origin": f"http://127.0.0.1:{server.server_port}",
                    "pages": [{"path": "/", "heading": "Overview",
                               "action": {"role": "button", "name": "Continue"}}]}
            manifest = Path(tmp) / "pages.json"

            def run(folder):
                manifest.write_text(json.dumps(data))
                return subprocess.run([PAGES, manifest, Path(tmp)/folder], capture_output=True,
                                      text=True, timeout=35)

            good = run("proof")
            self.assertEqual(good.returncode, 0, good.stderr)
            for width in (390, 1280):
                filename = Path(tmp) / "proof" / f"1-{width}"
                self.assertEqual(filename.with_suffix(".png").read_bytes()[:4], b"\x89PNG")
                self.assertIn("Continue", filename.with_suffix(".yml").read_text())
            data["pages"][0]["path"] = "/missing"
            self.assertIn("HTTP 404", run("failed").stderr)
            data["origin"] = "https://example.com"
            self.assertIn("loopback", run("external").stderr)
