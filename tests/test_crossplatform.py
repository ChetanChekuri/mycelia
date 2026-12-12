"""Cross-platform behaviour: Codex lookup, output encoding and TLS trust."""
import io
import ssl
import sys
import unittest
import urllib.error
from unittest import mock

from mycelia import cli, codex
from mycelia.tools import http


class CodexExecutable(unittest.TestCase):
    def test_uses_full_path_when_found(self):
        with mock.patch.object(codex.shutil, "which", return_value=r"C:\npm\codex.cmd") as which:
            self.assertEqual(codex.executable(), r"C:\npm\codex.cmd")
        self.assertEqual(which.call_args.args[0], "codex")

    def test_falls_back_to_bare_name(self):
        with mock.patch.object(codex.shutil, "which", return_value=None):
            self.assertEqual(codex.executable(), "codex")

    def test_windows_lookup_variables_reach_subprocess(self):
        env = {"PATH": "x", "PATHEXT": ".COM;.EXE;.CMD", "COMSPEC": "cmd.exe", "OPENAI_API_KEY": "no"}
        with mock.patch.dict(codex.os.environ, env, clear=True):
            out = codex._environment()
        self.assertEqual(out["PATHEXT"], ".COM;.EXE;.CMD")
        self.assertEqual(out["COMSPEC"], "cmd.exe")
        self.assertNotIn("OPENAI_API_KEY", out)


class OutputEncoding(unittest.TestCase):
    def test_legacy_code_page_switched_to_utf8(self):
        legacy = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
        utf = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.object(sys, "stdout", legacy), mock.patch.object(sys, "stderr", utf):
            cli._utf8_streams()
            print("● ⎿ ✓", file=sys.stdout)  # would raise UnicodeEncodeError under cp1252
        self.assertEqual(legacy.encoding, "utf-8")
        self.assertEqual(utf.encoding, "utf-8")


class TrustStore(unittest.TestCase):
    def tearDown(self):
        http._ssl_context = None

    def test_requests_use_shared_verifying_context(self):
        ctx = http.ssl_context(refresh=True)
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(ctx.check_hostname)
        self.assertIs(http.ssl_context(), ctx)

    def test_certificate_failure_detected_through_urlerror(self):
        err = urllib.error.URLError(ssl.SSLCertVerificationError("unable to get local issuer"))
        self.assertTrue(http._is_cert_failure(err))
        self.assertFalse(http._is_cert_failure(urllib.error.URLError(TimeoutError())))

    def test_macos_refresh_adds_keychain_roots_and_keeps_verification(self):
        with mock.patch.object(http.sys, "platform", "darwin"), \
             mock.patch.dict(http.os.environ, {}, clear=False) as env, \
             mock.patch.object(http, "_macos_roots", return_value="") as roots:
            env.pop("SSL_CERT_FILE", None)
            ctx = http.ssl_context(refresh=True)
        roots.assert_called_once()
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)


if __name__ == "__main__":
    unittest.main()
