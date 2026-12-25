"""Deterministic offline tests for HTTP and tool-registry hardening."""

from __future__ import annotations

import io
import math
import ssl
import tempfile
import unittest
import urllib.error
import urllib.request
from email.utils import formatdate
from pathlib import Path
from unittest import mock

from mycelia.tools import http
from mycelia.tools.registry import Tool, ToolRegistry, ToolResult, validate


class FakeResponse:
    def __init__(self, data: bytes, final_url: str = ""):
        self.data = data
        self.final_url = final_url

    def read(self, n: int | None = None):
        if n is None:
            return self.data
        return self.data[:n]

    def geturl(self):
        return self.final_url

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class HttpTestBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        patcher = mock.patch.object(http, "_CACHE_DIR", self.tmp / "cache")
        patcher.start()
        self.addCleanup(patcher.stop)
        p2 = mock.patch.object(http, "_cache_enabled", True)
        p2.start()
        self.addCleanup(p2.stop)
        p3 = mock.patch.object(http, "_throttle", lambda host: None)
        p3.start()
        self.addCleanup(p3.stop)


class UrlSafetyTest(HttpTestBase):
    def test_rejects_unsafe_schemes_userinfo_and_control_characters(self):
        bad = [
            "ftp://example.com/file",
            "file:///etc/passwd",
            "javascript:alert(1)",
            "https://user:pass@example.com/x",
            "https://user@example.com/x",
            "https:///no-host",
            "https://example.com:badport/x",
            "https://example.com/a\nb",
            "",
            "   ",
        ]
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("fetched an unsafe URL")):
            for url in bad:
                with self.assertRaises(http.HttpError, msg=url):
                    http.get_json(url)

    def test_redirect_handler_blocks_downgrades_and_bad_targets(self):
        handler = http._SafeRedirectHandler()
        req = urllib.request.Request("https://example.com/start")
        for target in ("http://example.com/plain", "file:///etc/passwd",
                       "https://user:pass@example.com/x"):
            with self.assertRaises(http.HttpError, msg=target):
                handler.redirect_request(req, None, 302, "Found", {}, target)

    def test_credentials_do_not_follow_a_redirect_to_another_origin(self):
        handler = http._SafeRedirectHandler()
        req = urllib.request.Request("https://example.com/start", headers={
            "Authorization": "Bearer secret", "X-Api-Key": "secret", "Accept": "application/json"})
        for target in ("https://evil.example/x", "https://example.com:8443/x"):
            new = handler.redirect_request(req, None, 302, "Found", {}, target)
            self.assertEqual(new.headers, {"Accept": "application/json"}, target)
        same = handler.redirect_request(req, None, 302, "Found", {}, "https://example.com/next")
        self.assertEqual(same.get_header("Authorization"), "Bearer secret")

    def test_final_redirect_url_is_revalidated(self):
        with mock.patch("urllib.request.urlopen",
                        return_value=FakeResponse(b'{"ok": true}', final_url="file:///etc/passwd")):
            with self.assertRaises(http.HttpError):
                http.get_json("https://example.com/start")
        with mock.patch("urllib.request.urlopen",
                        return_value=FakeResponse(b'{"ok": true}', final_url="http://example.com/plain")):
            with self.assertRaises(http.HttpError):
                http.get_json("https://example.com/start")


class ResponseSafetyTest(HttpTestBase):
    def test_oversized_response_is_rejected_and_not_cached(self):
        with mock.patch.object(http, "MAX_RESPONSE_BYTES", 16), \
             mock.patch("urllib.request.urlopen",
                        side_effect=lambda *a, **k: FakeResponse(b'{"data": "0123456789abcdef"}')) as fetch:
            with self.assertRaises(http.HttpError) as ctx:
                http.get_json("https://api.example/items", retries=1)
            self.assertIn("too large", str(ctx.exception))
            with self.assertRaises(http.HttpError):
                http.get_json("https://api.example/items", retries=1)
        self.assertEqual(fetch.call_count, 2)
        self.assertFalse((self.tmp / "cache").exists() and any((self.tmp / "cache").iterdir()))

    def test_cut_off_body_is_retried_and_not_cached(self):
        cut = FakeResponse(b"half")
        cut.length = 100                    # what http.client leaves unread after a dropped connection
        with mock.patch("urllib.request.urlopen", side_effect=[cut, FakeResponse(b"whole")]), \
             mock.patch.object(http.time, "sleep"):
            self.assertEqual(http.get_text("https://api.example/items", retries=2), "whole")
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("not cached")):
            self.assertEqual(http.get_text("https://api.example/items"), "whole")

    def test_unwritable_cache_folder_does_not_stop_a_run(self):
        with mock.patch.object(Path, "mkdir", side_effect=OSError(30, "Read-only file system")):
            http.configure(cache=True)

    def test_error_message_redacts_query_secrets_and_body_snippet(self):
        url = "https://api.example/items?key=HIDDENQUERY&x=1"
        body = b"api_key=SUPERSECRET Bearer TOKEN123\nmore\x00stuff " + b"x" * 500
        err = urllib.error.HTTPError(url, 404, "Not Found", {}, io.BytesIO(body))

        def fail(*a, **k):
            raise err

        with mock.patch("urllib.request.urlopen", side_effect=fail):
            with self.assertRaises(http.HttpError) as ctx:
                http.get_json(url, retries=1)
        msg = str(ctx.exception)
        self.assertTrue(msg.startswith("HTTP 404 for https://api.example/items"), msg)
        for secret in ("HIDDENQUERY", "SUPERSECRET", "TOKEN123"):
            self.assertNotIn(secret, msg)
        self.assertNotIn("\n", msg)
        self.assertNotIn("\x00", msg)
        self.assertLess(len(msg), 300)

    def test_non_json_response_is_an_http_error(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(b"<html>nope</html>")):
            with self.assertRaises(http.HttpError) as ctx:
                http.get_json("https://api.example/items", retries=1)
        self.assertIn("non-JSON", str(ctx.exception))


class RetryTest(HttpTestBase):
    def test_retry_after_is_bounded_and_parsed(self):
        self.assertEqual(http._retry_after({"Retry-After": "3"}), 3.0)
        self.assertEqual(http._retry_after({"Retry-After": "999"}), http.MAX_RETRY_AFTER)
        self.assertIsNone(http._retry_after({"Retry-After": "soon"}))
        self.assertIsNone(http._retry_after({"Retry-After": "nan"}))
        self.assertIsNone(http._retry_after({}))
        with mock.patch.object(http.time, "time", return_value=1_700_000_000.0):
            when = formatdate(1_700_000_030.0, usegmt=True)
            self.assertAlmostEqual(http._retry_after({"Retry-After": when}), 30.0, places=1)

    def test_retry_after_header_controls_sleep(self):
        def side(req, **kwargs):
            if not hasattr(side, "done"):
                side.done = True
                raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests",
                                             {"Retry-After": "2"}, io.BytesIO(b"slow down"))
            return FakeResponse(b'{"ok": true}')

        with mock.patch("urllib.request.urlopen", side_effect=side), \
             mock.patch.object(http.time, "sleep") as sleep:
            data = http.get_json("https://api.example/items", retries=2)
        self.assertEqual(data, {"ok": True})
        sleep.assert_called_once_with(2.0)

    def test_certificate_refresh_does_not_consume_a_retry(self):
        cert_error = urllib.error.URLError(ssl.SSLCertVerificationError(1, "bad cert"))
        calls = []

        def side(req, **kwargs):
            calls.append(req)
            if len(calls) == 1:
                raise cert_error
            return FakeResponse(b'{"ok": true}')

        contexts = []

        def ctx(refresh=False):
            contexts.append(bool(refresh))
            return mock.MagicMock(name="ssl-context")

        with mock.patch.object(http.sys, "platform", "darwin"), \
             mock.patch("urllib.request.urlopen", side_effect=side), \
             mock.patch.object(http, "ssl_context", side_effect=ctx), \
             mock.patch.object(http.time, "sleep") as sleep:
            data = http.get_json("https://api.example/items", retries=1)
        self.assertEqual(data, {"ok": True})
        self.assertEqual(len(calls), 2)
        self.assertIn(True, contexts)
        sleep.assert_not_called()


class CacheTest(HttpTestBase):
    def test_get_is_cached_by_url_headers_and_format(self):
        calls = []

        def side(req, **kwargs):
            calls.append(req)
            return FakeResponse(b'{"v": 1}')

        with mock.patch("urllib.request.urlopen", side_effect=side):
            self.assertEqual(http.get_json("https://api.example/items"), {"v": 1})
            self.assertEqual(http.get_json("https://api.example/items"), {"v": 1})
            self.assertEqual(http.get_json("https://api.example/items", headers={"X-Test": "a"}), {"v": 1})
            self.assertEqual(http.get_json("https://api.example/items", headers={"X-Test": "b"}), {"v": 1})
            self.assertEqual(http.get_text("https://api.example/items"), '{"v": 1}')
        self.assertEqual(len(calls), 4)

    def test_post_is_cached_by_body_but_a_graphql_error_is_not(self):
        calls = []

        def side(req, **kwargs):
            calls.append(req)
            return FakeResponse(b'{"v": 1}')

        with mock.patch("urllib.request.urlopen", side_effect=side):
            self.assertEqual(http.post_json("https://api.example/items", {"q": 1}), {"v": 1})
            self.assertEqual(len(calls), 1)
            http.post_json("https://api.example/items", {"q": 2})
            http.get_json("https://api.example/items")
        self.assertEqual(len(calls), 3)
        with mock.patch("urllib.request.urlopen",
                        side_effect=lambda *a, **k: FakeResponse(b'{"errors": ["busy"]}')) as fetch:
            http.post_json("https://api.example/items", {"q": 3})
            http.post_json("https://api.example/items", {"q": 3})
        self.assertEqual(fetch.call_count, 2)

    def test_stale_cache_entries_are_ignored(self):
        path = self.tmp / "cache" / "entry.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("old", encoding="utf-8")
        with mock.patch.object(http.time, "time", return_value=path.stat().st_mtime + http.CACHE_TTL_SECONDS + 10):
            hit, value = http._cache_read(path)
        self.assertFalse(hit)
        self.assertIsNone(value)


SCHEMA = {
    "type": "object",
    "properties": {
        "query": {"type": "string"},
        "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
        "ratio": {"type": "number"},
        "flag": {"type": "boolean"},
        "ids": {"type": "array", "items": {"type": "string"}},
        "mode": {"type": "string", "enum": ["a", "b"]},
        "worker": {"type": ["string", "integer"]},
        "nested": {"type": "object", "properties": {"x": {"type": "integer"}}, "required": ["x"]},
    },
    "required": ["query"],
}


class RegistryValidationTest(unittest.TestCase):
    def test_rejects_values_that_used_to_be_stringified(self):
        for value in (None, True, False, [1], {"a": 1}, float("nan")):
            clean, problems = validate(SCHEMA, {"query": value})
            self.assertNotIn("query", clean, value)
            self.assertTrue(any("query" in p for p in problems), (value, problems))

    def test_valid_model_calls_are_accepted(self):
        """Shapes models really send: a numeric id, 10.0 for an integer, null for "not given"."""
        clean, problems = validate(SCHEMA, {"query": 34798037, "limit": 10.0, "mode": None, "ids": [2244]})
        self.assertEqual(problems, [])
        self.assertEqual(clean, {"query": "34798037", "limit": 10, "ids": ["2244"]})
        self.assertIsInstance(clean["limit"], int)
        clean, problems = validate(SCHEMA, {"query": "x", "limit": None})
        self.assertEqual((clean["limit"], problems), (10, []))
        _, problems = validate(SCHEMA, {"query": "x", "limit": 10.5})
        self.assertTrue(problems)

    def test_booleans_are_not_numbers_or_integers(self):
        for key in ("limit", "ratio"):
            clean, problems = validate(SCHEMA, {"query": "x", key: True})
            self.assertNotIn(key, clean)
            self.assertTrue(problems)

    def test_nonfinite_numbers_are_rejected(self):
        for value in (float("nan"), float("inf"), float("-inf"), "NaN", "inf"):
            clean, problems = validate(SCHEMA, {"query": "x", "ratio": value})
            self.assertNotIn("ratio", clean, value)
            self.assertTrue(problems, (value, problems))

    def test_boolean_strings_must_be_explicit(self):
        _, problems = validate(SCHEMA, {"query": "x", "flag": "maybe"})
        self.assertTrue(problems)
        clean, problems = validate(SCHEMA, {"query": "x", "flag": "false"})
        self.assertEqual(problems, [])
        self.assertIs(clean["flag"], False)
        clean, problems = validate(SCHEMA, {"query": "x", "flag": "yes"})
        self.assertEqual(problems, [])
        self.assertIs(clean["flag"], True)

    def test_union_types_work_without_coercing_bad_values(self):
        clean, problems = validate(SCHEMA, {"query": "x", "worker": "solo"})
        self.assertEqual(problems, [])
        self.assertEqual(clean["worker"], "solo")
        clean, problems = validate(SCHEMA, {"query": "x", "worker": 3})
        self.assertEqual(problems, [])
        self.assertEqual(clean["worker"], 3)
        clean, problems = validate(SCHEMA, {"query": "x", "worker": True})
        self.assertNotIn("worker", clean)
        self.assertTrue(problems)
        clean, problems = validate(SCHEMA, {"query": "x", "worker": {"a": 1}})
        self.assertNotIn("worker", clean)
        self.assertTrue(problems)

    def test_out_of_range_clamps_clean_value_but_reports_problem(self):
        clean, problems = validate(SCHEMA, {"query": "x", "limit": 9999})
        self.assertEqual(clean["limit"], 50)
        self.assertTrue(any("limit" in p for p in problems))
        clean, problems = validate(SCHEMA, {"query": "x", "limit": 0})
        self.assertEqual(clean["limit"], 1)
        self.assertTrue(any("limit" in p for p in problems))

    def test_defaults_are_validated(self):
        bad = {"type": "object", "properties": {"limit": {"type": "integer", "default": "not-an-int"}}}
        _, problems = validate(bad, {})
        self.assertTrue(any("default" in p for p in problems))
        out_of_range = {"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1,
                                                                    "default": 0}}}
        _, problems = validate(out_of_range, {})
        self.assertTrue(any("default" in p for p in problems))

    def test_nested_arrays_and_objects_are_checked(self):
        clean, problems = validate(SCHEMA, {"query": "x", "ids": ["A", True]})
        self.assertTrue(any("ids[1]" in p for p in problems))
        clean, problems = validate(SCHEMA, {"query": "x", "nested": {"x": 2}})
        self.assertEqual(problems, [])
        self.assertEqual(clean["nested"], {"x": 2})
        _, problems = validate(SCHEMA, {"query": "x", "nested": {"x": "no"}})
        self.assertTrue(any("nested.x" in p for p in problems))
        _, problems = validate(SCHEMA, {"query": "x", "nested": {"y": 1}})
        self.assertTrue(any("nested.y" in p for p in problems))
        _, problems = validate(SCHEMA, {"query": "x", "nested": {}})
        self.assertTrue(any("nested.x" in p for p in problems))


class RegistryCallTest(unittest.TestCase):
    def setUp(self):
        self.reg = ToolRegistry()
        self.seen = []

        def lookup(query: str, limit: int = 10) -> ToolResult:
            self.seen.append((query, limit))
            return ToolResult(ok=True, summary="ok", data={"query": query, "limit": limit})

        self.reg.register(Tool("lookup", "test", ("literature",), "Lookup.", SCHEMA, lookup))
        self.observer = mock.Mock()
        self.reg.observer = self.observer

    def test_invalid_arguments_are_rejected_before_dispatch_and_not_counted(self):
        for args in ({"query": None}, {"limit": 1},
                     {"query": "x", "limit": True}, {"query": "x", "ratio": math.nan}):
            res = self.reg.call("lookup", args)
            self.assertFalse(res.ok, args)
            self.assertIn("invalid arguments", res.error)
        self.assertEqual(self.seen, [])
        self.observer.assert_not_called()

    def test_out_of_range_limit_runs_clamped_with_a_note(self):
        res = self.reg.call("lookup", {"query": "x", "limit": 100})
        self.assertTrue(res.ok, res.error)
        self.assertEqual(self.seen, [("x", 50)])
        self.assertIn("used 50", res.summary)

    def test_unknown_tool_and_bad_shapes_never_raise_or_count(self):
        for name, args in ((None, {}), (3, {}), ("missing", {}), (["x"], {})):
            res = self.reg.call(name, args)
            self.assertFalse(res.ok)
        self.observer.assert_not_called()

    def test_unknown_argument_is_ignored_with_note(self):
        res = self.reg.call("lookup", {"query": "x", "extra": 1})
        self.assertTrue(res.ok)
        self.assertEqual(self.seen, [("x", 10)])
        self.assertIn("extra", res.summary)
        self.observer.assert_called_once_with("lookup")

    def test_role_scope_and_unavailable_check_before_dispatch(self):
        res = self.reg.call("lookup", {"query": "x"}, role="chem")
        self.assertFalse(res.ok)
        self.assertIn("role", res.error)
        self.assertEqual(self.seen, [])
        self.observer.assert_not_called()
        self.reg.register(Tool("ghost", "test", ("*",), "Ghost.", SCHEMA, lambda **k: ToolResult(ok=True),
                              available=False, requires="not installed"))
        res = self.reg.call("ghost", {"query": "x"})
        self.assertFalse(res.ok)
        self.assertIn("not available", res.error)
        self.observer.assert_not_called()

    def test_bad_tool_return_is_a_result_not_a_crash(self):
        self.reg.register(Tool("bad", "test", ("*",), "Bad.", SCHEMA, lambda **k: "not a result"))
        res = self.reg.call("bad", {"query": "x"})
        self.assertFalse(res.ok)
        self.assertIn("invalid result", res.error)

    def test_tool_exception_is_a_result_and_observer_counts_dispatch(self):
        def boom(**kwargs):
            raise RuntimeError("exploded")

        self.reg.register(Tool("boom", "test", ("*",), "Boom.", SCHEMA, boom))
        res = self.reg.call("boom", {"query": "x"})
        self.assertFalse(res.ok)
        self.assertIn("RuntimeError", res.error)
        self.observer.assert_called_once_with("boom")


if __name__ == "__main__":
    unittest.main()
