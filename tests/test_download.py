"""Exercise actual HTTP range resume and restart behavior through a local test server."""

import importlib.util
import io
import json
import tempfile
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("download_kitti_http_test", ROOT / "scripts/download_kitti.py")
downloader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(downloader)


class DownloadTests(unittest.TestCase):
    def exercise_transfer(self, honor_range):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("training/label_2/000001.txt", "Car\n" * 100)
        payload = buffer.getvalue()
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(dict(self.headers))
                offset = 0
                if honor_range and self.headers.get("Range"):
                    offset = int(self.headers["Range"].split("=")[1].split("-")[0])
                body = payload[offset:]
                self.send_response(206 if offset else 200)
                if offset:
                    self.send_header("Content-Range", f"bytes {offset}-{len(payload)-1}/{len(payload)}")
                self.send_header("ETag", '"fixture-v1"')
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / "fixture.zip"
                part = target.with_suffix(".zip.part")
                part.write_bytes(payload[:80])
                part.with_suffix(".part.json").write_text(json.dumps({"validator": '"fixture-v1"'}))
                downloader.download(f"http://127.0.0.1:{server.server_port}/fixture.zip", target)
                self.assertEqual(target.read_bytes(), payload)
                self.assertEqual(requests[0]["Range"], "bytes=80-")
                self.assertFalse(part.exists())
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_consistent_http_partial_content_resumes(self):
        self.exercise_transfer(honor_range=True)

    def test_server_ignoring_range_restarts_instead_of_appending(self):
        self.exercise_transfer(honor_range=False)
