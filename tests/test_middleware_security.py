import http.client
import json
import tempfile
import threading
import time
import unittest
from http.server import HTTPServer
from pathlib import Path

from srt1_platform.middleware import SRT1RequestHandler


class _Engine:
    manifest = {"private": "manifest"}

    def __init__(self):
        self.tasks = []

    def set_task(self, task, context=None):
        self.tasks.append(task)
        return {"status": "task_set", "task": task}

    def get_status(self):
        return {"status": "ready"}


class _CapturedResponse:
    def __init__(self, response, body):
        self.status = response.status
        self._headers = {key.lower(): value for key, value in response.getheaders()}
        self._body = body

    def getheader(self, name):
        return self._headers.get(name.lower())

    def read(self):
        return self._body


class MiddlewareSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        self.pwa = root / "pwa"
        self.pwa.mkdir()
        (self.pwa / "index.html").write_text("safe dashboard", encoding="utf-8")
        (root / "secret.txt").write_text("must not escape", encoding="utf-8")

        class Handler(SRT1RequestHandler):
            engine = _Engine()
            auth_token = "test-session-token"
            allowed_origins = {"http://127.0.0.1"}
            pwa_directory = str(self.pwa)

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.temp.cleanup()

    def request(self, method, path, body=None, headers=None):
        encoded = None if body is None else json.dumps(body)
        request_headers = dict(headers or {})
        if encoded is not None:
            request_headers["Content-Type"] = "application/json"
        for attempt in range(3):
            connection = http.client.HTTPConnection(*self.server.server_address, timeout=5)
            try:
                connection.request(method, path, body=encoded, headers=request_headers)
                response = connection.getresponse()
                return _CapturedResponse(response, response.read())
            except ConnectionAbortedError:
                if attempt == 2:
                    raise
                time.sleep(0.05)
            finally:
                connection.close()

    def test_attacker_origin_preflight_is_rejected_without_cors_wildcard(self):
        response = self.request(
            "OPTIONS",
            "/task",
            headers={"Origin": "https://attacker.example", "Access-Control-Request-Method": "POST"},
        )
        self.assertEqual(response.status, 403)
        self.assertNotEqual(response.getheader("Access-Control-Allow-Origin"), "*")
        response.read()

    def test_mutation_requires_bearer_session_token(self):
        response = self.request("POST", "/task", {"task": "unauthorized"})
        self.assertEqual(response.status, 401)
        response.read()

        response = self.request(
            "POST",
            "/task",
            {"task": "authorized"},
            {"Authorization": "Bearer test-session-token"},
        )
        self.assertEqual(response.status, 200)
        self.assertEqual(json.loads(response.read())["task"], "authorized")

    def test_static_file_path_cannot_escape_pwa_root(self):
        response = self.request("GET", "/../secret.txt")
        body = response.read()
        self.assertEqual(response.status, 404)
        self.assertNotIn(b"must not escape", body)

if __name__ == "__main__":
    unittest.main()
