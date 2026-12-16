"""Every text file read or write names its encoding.

Windows defaults to a legacy code page, so a bare read_text() or open() works on
macOS and Linux and breaks on Windows as soon as a report holds a non-ASCII
character. This scans the source so the mistake fails on every platform.
"""

import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRS = ("mycelia", "evals", "scripts", "tests")


def _mode(call):
    if len(call.args) > 1 and isinstance(call.args[1], ast.Constant):
        return str(call.args[1].value)
    for kw in call.keywords:
        if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
            return str(kw.value.value)
    return "r"


def missing_encoding(source):
    """Line numbers of read_text/write_text/open calls with no encoding."""
    bad = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if name not in ("read_text", "write_text", "open"):
            continue
        if isinstance(f, ast.Attribute) and name == "open" and not isinstance(f.value, (ast.Name, ast.Attribute, ast.Call)):
            continue
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ("webbrowser", "os", "tarfile", "zipfile"):
            continue
        if any(kw.arg == "encoding" for kw in node.keywords):
            continue
        if name == "open" and "b" in _mode(node):
            continue
        bad.append(node.lineno)
    return bad


class EncodingTest(unittest.TestCase):
    def test_detector(self):
        self.assertEqual(missing_encoding("p.read_text()\nopen(x)\n"), [1, 2])
        self.assertEqual(missing_encoding("p.read_text(encoding='utf-8')\nopen(x, 'rb')\n"), [])

    def test_every_text_io_names_an_encoding(self):
        found = []
        for d in DIRS:
            for path in sorted((ROOT / d).rglob("*.py")):
                for line in missing_encoding(path.read_text(encoding="utf-8")):
                    found.append(f"{path.relative_to(ROOT)}:{line}")
        self.assertEqual(found, [], "add encoding=\"utf-8\" to: " + ", ".join(found))


if __name__ == "__main__":
    unittest.main()
