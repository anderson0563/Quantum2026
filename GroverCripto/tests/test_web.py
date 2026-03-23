import io
import json
import unittest

from grovercrypto.keyspace import DICTIONARY_SOURCE, KEYSPACE_SIZE
from grovercrypto.web import app


def call_app(path: str, method: str = "GET", body: bytes = b"", content_type: str = "application/json"):
    captured = {}

    def start_response(status, headers):
        captured["status"] = status
        captured["headers"] = headers

    environ = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "CONTENT_LENGTH": str(len(body)),
        "CONTENT_TYPE": content_type,
        "wsgi.input": io.BytesIO(body),
    }
    response_body = b"".join(app(environ, start_response))
    return captured["status"], dict(captured["headers"]), response_body


class WebAppTestCase(unittest.TestCase):
    def test_reference_endpoint(self):
        status, _, body = call_app("/api/reference")
        payload = json.loads(body.decode("utf-8"))

        self.assertEqual(status, "200 OK")
        self.assertEqual(payload["dictionary_size"], KEYSPACE_SIZE)
        self.assertEqual(payload["dictionary_source"], DICTIONARY_SOURCE)
        self.assertTrue(payload["randomized_order"])

    def test_invalid_json_is_rejected(self):
        status, _, body = call_app("/api/simulate", method="POST", body=b"{")
        payload = json.loads(body.decode("utf-8"))

        self.assertEqual(status, "400 Bad Request")
        self.assertIn("JSON valido", payload["error"])

    def test_static_path_traversal_is_blocked(self):
        status, _, body = call_app("/static/../README.md")
        payload = json.loads(body.decode("utf-8"))

        self.assertEqual(status, "400 Bad Request")
        self.assertIn("invalido", payload["error"])


if __name__ == "__main__":
    unittest.main()
