import json
import unittest
from unittest.mock import patch, MagicMock
from local_ollama import LocalOllama, MAX_RESPONSE_BYTES


class LocalProviderTests(unittest.TestCase):
    def setup_response(self, data=None, raw=None, status=200):
        conn = MagicMock()
        response = conn.getresponse.return_value
        response.status = status
        response.read.return_value = raw if raw is not None else json.dumps(data).encode()
        return conn

    def test_exact_loopback_endpoint_request_and_cleanup(self):
        conn = self.setup_response({"model": "fixture:latest", "response": "draft", "done": True, "done_reason": "stop", "eval_count": 2})
        with patch("local_ollama.http.client.HTTPConnection", return_value=conn) as constructor:
            r = LocalOllama("fixture:latest").propose("question", 5)
        constructor.assert_called_once_with("127.0.0.1", 11434, timeout=45)
        args, kwargs = conn.request.call_args
        self.assertEqual(args, ("POST", "/api/generate"))
        body = json.loads(kwargs["body"])
        self.assertEqual(body["options"]["num_predict"], 5)
        self.assertIs(body["stream"], False)
        self.assertNotIn("Authorization", kwargs["headers"])
        self.assertEqual(r.proposal, "draft")
        conn.close.assert_called_once()

    def test_error_redirect_oversize_and_malformed_are_rejected(self):
        for conn in (self.setup_response({}, status=302),
                     self.setup_response(raw=b"a" * (MAX_RESPONSE_BYTES + 1)),
                     self.setup_response(raw=b"not JSON"),
                     self.setup_response(raw=b'{"done": true, "done": true}')):
            with self.subTest(conn=conn), patch("local_ollama.http.client.HTTPConnection", return_value=conn):
                with self.assertRaises((RuntimeError, ValueError)):
                    LocalOllama("fixture:latest").propose("question", 5)
                conn.request.assert_called_once()
                conn.close.assert_called_once()

    def test_incomplete_wrong_model_and_overrun_rejected(self):
        base = {"model": "fixture:latest", "response": "draft", "done": True, "done_reason": "stop", "eval_count": 2}
        for update in ({"done": False}, {"done_reason": "length"}, {"model": "other"}, {"eval_count": 6}, {"eval_count": True}):
            with self.subTest(update=update), patch("local_ollama.http.client.HTTPConnection",
                    return_value=self.setup_response({**base, **update})):
                with self.assertRaises(ValueError):
                    LocalOllama("fixture:latest").propose("question", 5)

    def test_cloud_names_rejected(self):
        for name in ("cloud", "example:cloud", "https://ollama.com", "bad model"):
            # URI-like strings are not accepted model identifiers.
            with self.subTest(name=name), self.assertRaises(ValueError):
                LocalOllama(name)
