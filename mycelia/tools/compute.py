"""Python execution in an isolated-mode subprocess (not a security sandbox).

OFF BY DEFAULT, and that is a deliberate security decision, not an oversight.

This harness runs a perpetual loop driven by a language model. If you give that
loop the ability to execute arbitrary generated Python, you have given a
non-deterministic process your user account's privileges, forever, unattended.
A prompt-injected paper abstract from a tool result is then a code-execution
path.

What is actually implemented here:

  * execution in a separate interpreter process (`-I`, isolated mode: no user
    site-packages, PYTHON* env vars ignored, and provider keys stripped)
  * a hard wall-clock timeout, enforced by killing the process
  * a working directory confined to the run's scratch dir
  * output truncation so a runaway print cannot blow the context budget

What is NOT implemented, and what you should not pretend to yourself:

  * this is NOT an OS or security sandbox. The child process still runs with
    the user's privileges: it can read your filesystem, open sockets and use
    the network. There is no seccomp, no container, no user namespace.

If you need this for real, run the whole harness inside a container with no
credentials mounted and an egress allowlist. Enable with --allow-code-exec
only when you understand the above.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .registry import ToolRegistry, ToolResult

PREAMBLE = """\
import math, json, statistics, itertools, re, random, collections
from fractions import Fraction
"""


def register(reg: ToolRegistry, *, enabled: bool = False, workdir: Path | None = None) -> None:
    wd = Path(workdir or Path(tempfile.gettempdir()) / "mycelia-scratch")
    if enabled:
        wd.mkdir(parents=True, exist_ok=True)

    @reg.add(
        "python_exec",
        category="code_execution",
        roles=("compute", "chem"),
        description=(
            "Run a short Python snippet and capture stdout. Use it for arithmetic, unit "
            "conversion (pIC50 <-> nM), statistics over values you already retrieved, "
            "and small data wrangling. math, json, statistics, itertools, re, random and "
            "collections are pre-imported. SECURITY: this starts an isolated-mode Python "
            "subprocess (-I), NOT an OS or security sandbox: code runs as your user and "
            "can read local files and use the network. Print your result — the return "
            "value is not captured."
        ),
        parameters={
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Python source. Print your output."},
                "timeout_s": {"type": "integer", "default": 10, "minimum": 1, "maximum": 60},
            },
            "required": ["code"],
        },
        available=enabled,
        requires="restart with --allow-code-exec (read the security note in tools/compute.py first)",
    )
    def python_exec(code: str, timeout_s: int = 10) -> ToolResult:
        # Never share a script path between workers or inherit provider keys.
        # The interpreter still has the user's filesystem and network access.
        env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}
        try:
            with tempfile.TemporaryDirectory(dir=wd) as scratch:
                proc = subprocess.run(
                    [sys.executable, "-I", "-S", "-"],
                    input=PREAMBLE + "\n" + code,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=timeout_s,
                    cwd=scratch,
                    env=env,
                )
        except subprocess.TimeoutExpired:
            return ToolResult(
                ok=False,
                error=f"timed out after {timeout_s}s and was killed. "
                f"Simplify the computation or avoid loops over large ranges.",
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(ok=False, error=f"could not start interpreter: {exc}")

        out = (proc.stdout or "").strip()
        err = (proc.stderr or "").strip()
        if len(out) > 3000:
            out = out[:3000] + f"\n… [truncated, {len(proc.stdout)} chars total]"
        if proc.returncode != 0:
            tail = err.splitlines()[-6:]
            return ToolResult(
                ok=False,
                error="python exited {} :\n{}".format(proc.returncode, "\n".join(tail)),
                data={"stdout": out},
            )
        if not out:
            return ToolResult(
                ok=True,
                summary="ran cleanly but printed nothing. Remember to print() the result.",
                data={"stdout": ""},
            )
        return ToolResult(ok=True, summary=f"stdout:\n{out}", data={"stdout": out})
