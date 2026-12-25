"""A provider key must not follow a redirect to another host.

urllib replays ordinary request headers to whatever host a 3xx response names,
so an `Authorization` header added the usual way can be handed to a third
party. `add_unredirected_header` keeps the credential on the first request.
"""

import io
import json
import unittest
import urllib.request
from unittest import mock

from mycelia.config import Config
from mycelia.llm import ModelClient


class TestPostKeepsCredentialsUnredirected(unittest.TestCase):
    def _capture_request(self, headers):
        captured = {}

        def fake_urlopen(req, timeout=None):
            captured["req"] = req
            return io.BytesIO(json.dumps({"ok": True}).encode())

        client = ModelClient.__new__(ModelClient)
        client.cfg = Config()
        with mock.patch.object(urllib.request, "urlopen", fake_urlopen):
            ModelClient._post(client, "https://api.example.com/v1/chat",
                              {"model": "m"}, headers)
        return captured["req"]

    def test_authorization_is_unredirected(self):
        req = self._capture_request({
            "Authorization": "Bearer secret-value",
            "Content-Type": "application/json",
        })
        unredirected = {k.lower() for k in req.unredirected_hdrs}
        self.assertIn("authorization", unredirected)
        # The descriptive header may follow a redirect; the credential may not.
        self.assertEqual(req.unredirected_hdrs.get("Authorization"),
                         "Bearer secret-value")
        self.assertTrue(req.has_header("Content-type"))

    def test_other_credential_header_names_are_unredirected(self):
        for name in ("x-api-key", "api-key", "x-goog-api-key"):
            with self.subTest(header=name):
                req = self._capture_request({name: "secret-value"})
                unredirected = {k.lower() for k in req.unredirected_hdrs}
                self.assertIn(name, unredirected)

    def test_payload_still_reaches_the_provider(self):
        req = self._capture_request({"Authorization": "Bearer k"})
        self.assertEqual(json.loads(req.data.decode()), {"model": "m"})
        self.assertEqual(req.get_method(), "POST")


if __name__ == "__main__":
    unittest.main()
