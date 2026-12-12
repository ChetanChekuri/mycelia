"""Mycelia — a steerable, perpetual agent harness for computational drug discovery.

Working name. Check trademark availability before public use.
"""

import sys as _sys

# Must stay Python 3.0-compatible syntax: runs before any 3.10-only module is parsed.
if _sys.version_info < (3, 10):
    _sys.stderr.write("Mycelia requires Python 3.10 or newer; you are running %d.%d.%d\n"
                      % _sys.version_info[:3])
    raise SystemExit(1)

__version__ = "0.1.0"
