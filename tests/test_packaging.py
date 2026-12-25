"""Packaging metadata: bundled package data (static UI and showcase cases)."""

from __future__ import annotations

import fnmatch
import re
import unittest
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    tomllib = None

ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = ROOT / "pyproject.toml"
PACKAGE = ROOT / "mycelia"


def load_toml():
    text = PYPROJECT.read_text(encoding="utf-8")
    if tomllib is not None:
        return tomllib.loads(text)
    # Minimal fallback for Python 3.10: read the one-line mycelia list.
    section = text.split("[tool.setuptools.package-data]", 1)[1].split("\n[", 1)[0]
    line = next(l for l in section.splitlines() if l.strip().startswith("mycelia"))
    values = re.findall(r'"([^"]+)"', line)
    return {"tool": {"setuptools": {"package-data": {"mycelia": values}}}}


def package_data_patterns():
    return load_toml()["tool"]["setuptools"]["package-data"]["mycelia"]


def covered(rel_path: str, patterns) -> bool:
    return any(fnmatch.fnmatch(rel_path, pattern) for pattern in patterns)


class PackageDataTests(unittest.TestCase):
    def test_pyproject_includes_webui_and_cases(self):
        patterns = package_data_patterns()
        self.assertIn("webui_static/*", patterns)
        self.assertIn("cases/*.json", patterns)

    def test_showcase_cases_are_covered(self):
        patterns = package_data_patterns()
        cases = sorted((PACKAGE / "cases").glob("*.json"))
        self.assertTrue(cases, "expected bundled showcase case JSON")
        names = {p.name for p in cases}
        self.assertIn("jak1_crohn.json", names)
        for path in cases:
            rel = path.relative_to(PACKAGE).as_posix()
            self.assertTrue(covered(rel, patterns), f"{rel} not covered by {patterns}")

    def test_every_non_python_package_file_is_covered(self):
        patterns = package_data_patterns()
        missing = []
        for path in sorted(PACKAGE.rglob("*")):
            if not path.is_file() or path.suffix in (".py", ".pyc"):
                continue
            if "__pycache__" in path.parts:
                continue
            rel = path.relative_to(PACKAGE).as_posix()
            if not covered(rel, patterns):
                missing.append(rel)
        self.assertEqual(missing, [], f"package data patterns {patterns} omit {missing}")

    def test_build_backend_and_package_discovery(self):
        data = load_toml()
        self.assertEqual(data["build-system"]["build-backend"], "setuptools.build_meta")
        include = data["tool"]["setuptools"]["packages"]["find"]["include"]
        self.assertEqual(include, ["mycelia*"])
        self.assertTrue((PACKAGE / "__init__.py").is_file())


if __name__ == "__main__":
    unittest.main()
