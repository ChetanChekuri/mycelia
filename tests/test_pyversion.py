"""The package refuses to import on Python older than 3.10 with a one-line message."""

import runpy
import unittest
from collections import namedtuple
from unittest.mock import patch

import mycelia

_V = namedtuple("version_info", "major minor micro releaselevel serial")


class PythonVersionGuardTests(unittest.TestCase):
    def run_init(self, version):
        with patch("sys.version_info", _V(*version, "final", 0)), \
                patch("sys.stderr") as err:
            with self.assertRaises(SystemExit) as cm:
                runpy.run_path(mycelia.__file__)
        return cm.exception.code, "".join(c.args[0] for c in err.write.call_args_list)

    def test_old_python_exits_with_one_line(self):
        code, msg = self.run_init((3, 9, 6))
        self.assertEqual(code, 1)
        self.assertEqual(msg, "Mycelia requires Python 3.10 or newer; you are running 3.9.6\n")

    def test_supported_python_passes(self):
        with patch("sys.version_info", _V(3, 10, 0, "final", 0)):
            runpy.run_path(mycelia.__file__)


if __name__ == "__main__":
    unittest.main()
