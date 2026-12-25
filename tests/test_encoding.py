"""Every text file read or write names its encoding.

Windows defaults to a legacy code page, so a bare read_text() or open() works on
macOS and Linux and breaks on Windows as soon as a report holds a non-ASCII
character. The same applies to subprocess calls that decode output as text
(text=True / universal_newlines=True) without naming an encoding. This scans
the source so the mistake fails on every platform.
"""

import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRS = ("mycelia", "evals", "scripts", "tests")

_EXEMPT_OPEN = {"webbrowser", "os", "tarfile", "zipfile"}
_SUBPROCESS_CALLS = {"run", "Popen", "check_output", "check_call", "call"}


def _names_encoding(call):
    """True when the call passes an explicit, non-None encoding keyword."""
    for kw in call.keywords:
        if kw.arg == "encoding":
            if isinstance(kw.value, ast.Constant) and kw.value.value is None:
                continue
            return True
    return False


def _mode(call, method):
    """Mode string for open()/Path.open(): method.open(mode) vs open(path, mode)."""
    if method:
        args = call.args
    else:
        args = call.args[1:]
    if args and isinstance(args[0], ast.Constant):
        return "r" if args[0].value is None else str(args[0].value)
    for kw in call.keywords:
        if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
            return "r" if kw.value.value is None else str(kw.value.value)
    return "r"


def _exempt_open(func):
    """Known non-file opens: browsers, fd-level OS libraries and urllib openers."""
    value = func.value
    if isinstance(value, ast.Name):
        return value.id in _EXEMPT_OPEN or value.id.lower().endswith("opener")
    if isinstance(value, ast.Attribute):
        return value.attr.lower().endswith("opener")
    return False


def _is_text_true(kw):
    return (kw.arg in ("text", "universal_newlines")
            and isinstance(kw.value, ast.Constant) and kw.value.value is True)


def _missing_subprocess_encoding(call):
    func = call.func
    if isinstance(func, ast.Attribute):
        if not (isinstance(func.value, ast.Name) and func.value.id == "subprocess"):
            return False
        name = func.attr
    elif isinstance(func, ast.Name):
        name = func.id
    else:
        return False
    if name not in _SUBPROCESS_CALLS:
        return False
    if not any(_is_text_true(kw) for kw in call.keywords):
        return False
    return not _names_encoding(call)


def missing_encoding(source):
    """Line numbers of text read/write/open and decoded subprocess calls with no encoding."""
    bad = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        method = isinstance(f, ast.Attribute)
        name = f.attr if method else getattr(f, "id", "")
        if name in ("read_text", "write_text", "open"):
            if method and name == "open" and _exempt_open(f):
                continue
            if name == "open" and "b" in _mode(node, method):
                continue
            if _names_encoding(node):
                continue
            bad.append(node.lineno)
        elif _missing_subprocess_encoding(node):
            bad.append(node.lineno)
    return bad


class EncodingTest(unittest.TestCase):
    def test_detector(self):
        self.assertEqual(missing_encoding("p.read_text()\nopen(x)\n"), [1, 2])
        self.assertEqual(missing_encoding("p.read_text(encoding='utf-8')\nopen(x, 'rb')\n"), [])
        self.assertEqual(missing_encoding("(path / 'x').open()\nPath('x').open('rb')\n"), [1])
        self.assertEqual(missing_encoding("Path('x').open(mode='wb')\n"
                                          "Path('x').open(encoding='utf-8')\n"
                                          "webbrowser.open(url)\nos.open(path, flags)\n"
                                          "opener.open(req, timeout=timeout)\n"), [])
        self.assertEqual(missing_encoding("p.read_text(encoding=None)\n"), [1])

    def test_detector_flags_decoded_subprocess_without_encoding(self):
        src = (
            "subprocess.run(['x'], text=True)\n"                         # 1 flagged
            "subprocess.run(['x'], text=True, encoding='utf-8')\n"       # 2 ok
            "subprocess.Popen(['x'], universal_newlines=True)\n"         # 3 flagged
            "subprocess.run(['x'], capture_output=True)\n"               # 4 ok
            "subprocess.run(['x'], text=False)\n"                        # 5 ok
            "subprocess.run(['x'], text=True, encoding=None)\n"          # 6 flagged
            "subprocess.run(['x'], capture_output=True, text=True,\n"    # 7 ok:
            "               encoding='utf-8')\n"                         #   encoding passes
            "not_subprocess.run(['x'], text=True)\n"                     # 9 ok
            "subprocess.run(['x'],\n"                                    # 10 flagged
            "               text=True)\n"                                # 11 ok
        )
        self.assertEqual(missing_encoding(src), [1, 3, 6, 10])

    def test_every_text_io_names_an_encoding(self):
        found = []
        for d in DIRS:
            if not (ROOT / d).exists():
                continue
            for path in sorted((ROOT / d).rglob("*.py")):
                for line in missing_encoding(path.read_text(encoding="utf-8")):
                    found.append(f"{path.relative_to(ROOT)}:{line}")
        self.assertEqual(found, [], "add encoding=\"utf-8\" to: " + ", ".join(found))


if __name__ == "__main__":
    unittest.main()
