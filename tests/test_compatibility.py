"""Cross-platform compatibility regressions: piped stdin encoding and Win32 prototypes."""

import ctypes
import io
import os
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

from mycelia import cli, ui
from mycelia.tools import ToolRegistry, bio

ROOT = Path(__file__).resolve().parents[1]


class StdinEncodingTests(unittest.TestCase):
    def test_piped_stdin_is_decoded_as_utf8(self):
        env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONIOENCODING"}
        env["PYTHONIOENCODING"] = "latin-1"
        code = "from mycelia import cli; cli._utf8_streams(); print(input())"
        text = "café — 目标"
        done = subprocess.run([sys.executable, "-c", code], input=(text + "\n").encode("utf-8"),
                              capture_output=True, cwd=ROOT, env=env, timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
        self.assertEqual(done.stdout.decode("utf-8").strip(), text)

    def test_reconfigure_helpers(self):
        interactive = mock.Mock(encoding="cp1252")
        interactive.isatty.return_value = True
        piped = mock.Mock(encoding="cp1252")
        piped.isatty.return_value = False
        for stream, expect in ((interactive, False), (piped, True)):
            with mock.patch.object(cli.sys, "stdin", stream), \
                    mock.patch.object(cli.sys, "stdout", io.StringIO()), \
                    mock.patch.object(cli.sys, "stderr", io.StringIO()):
                cli._utf8_streams()
            if expect:
                stream.reconfigure.assert_called_once_with(encoding="utf-8", errors="replace")
            else:
                stream.reconfigure.assert_not_called()

    def test_closed_stdin_does_not_crash(self):
        closed = mock.Mock(encoding="cp1252")
        closed.isatty.side_effect = ValueError("I/O operation on closed file")
        with mock.patch.object(cli.sys, "stdin", closed), \
                mock.patch.object(cli.sys, "stdout", io.StringIO()), \
                mock.patch.object(cli.sys, "stderr", io.StringIO()):
            cli._utf8_streams()
        closed.reconfigure.assert_not_called()


class WindowsVtPrototypeTests(unittest.TestCase):
    def test_win32_prototypes_are_declared(self):
        kernel = mock.Mock()
        kernel.GetStdHandle.return_value = 0x1234
        kernel.SetConsoleMode.return_value = 1
        self.assertTrue(ui._enable_windows_vt(kernel, ctypes))
        self.assertEqual(kernel.GetStdHandle.argtypes, [ctypes.c_uint32])
        self.assertIs(kernel.GetStdHandle.restype, ctypes.c_void_p)
        self.assertEqual(kernel.GetConsoleMode.argtypes,
                         [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)])
        self.assertIs(kernel.GetConsoleMode.restype, ctypes.c_int)
        self.assertEqual(kernel.SetConsoleMode.argtypes, [ctypes.c_void_p, ctypes.c_uint32])
        self.assertIs(kernel.SetConsoleMode.restype, ctypes.c_int)
        kernel.GetStdHandle.assert_called_once_with(-11)
        kernel.SetConsoleMode.assert_called_once_with(0x1234, 7)

    def test_supports_colour_uses_prototypes_on_windows(self):
        kernel = mock.Mock()
        kernel.GetStdHandle.return_value = 0x42
        kernel.SetConsoleMode.return_value = 1
        fake_ctypes = types.SimpleNamespace(
            windll=types.SimpleNamespace(kernel32=kernel),
            c_void_p=ctypes.c_void_p, c_uint32=ctypes.c_uint32,
            c_int=ctypes.c_int, POINTER=ctypes.POINTER)
        out = mock.Mock()
        out.isatty.return_value = True
        with mock.patch.object(ui, "WINDOWS", True), \
                mock.patch.object(ui.sys, "stdout", out), \
                mock.patch.dict(ui.os.environ, {}, clear=False) as env, \
                mock.patch.dict(sys.modules, {"ctypes": fake_ctypes}):
            env.pop("NO_COLOR", None)
            env.pop("TERM", None)
            self.assertTrue(ui._supports_colour())
        self.assertEqual(kernel.GetStdHandle.argtypes, [ctypes.c_uint32])
        self.assertEqual(kernel.SetConsoleMode.argtypes, [ctypes.c_void_p, ctypes.c_uint32])

    def test_vt_failure_returns_false(self):
        kernel = mock.Mock()
        kernel.SetConsoleMode.return_value = 0
        self.assertFalse(ui._enable_windows_vt(kernel, ctypes))


class IncompleteUpstreamTests(unittest.TestCase):
    """A partial upstream reply must be an error, never an empty evidence result."""

    def setUp(self):
        self.reg = ToolRegistry()
        bio.register(self.reg)

    def test_europepmc_hits_without_records(self):
        def call(count):
            reply = {"hitCount": count, "resultList": {"result": []}}
            with mock.patch.object(bio.http, "get_json", return_value=reply):
                return self.reg.call("europepmc_abstracts", {"query": "x"})
        self.assertFalse(call(12).ok)
        self.assertTrue(call(0).ok and call(0).empty)

    def test_opentargets_unusable_rows(self):
        def call(count, rows):
            replies = [{"data": {"search": {"hits": [{"id": "EFO_1", "name": "d"}]}}},
                       {"data": {"disease": {"associatedTargets": {"count": count, "rows": rows}}}}]
            with mock.patch.object(bio.http, "post_json", side_effect=replies):
                return self.reg.call("opentargets_disease_targets", {"disease": "d"})
        self.assertFalse(call(5, []).ok)
        self.assertFalse(call(5, [{"score": 0.5, "target": None}]).ok)
        self.assertTrue(call(0, []).ok and call(0, []).empty)


if __name__ == "__main__":
    unittest.main()
