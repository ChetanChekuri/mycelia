"""How many workers a run may use.

``--workers`` takes:

- ``auto``: as many as the provider and this machine allow, up to the jobs
  planned per cycle;
- ``solo`` or ``0``: one worker and one job a cycle (verification still runs);
- a number: that many, held inside the allowed range.

The allowed range comes from two limits. Subscription providers (ChatGPT and
Claude plans) and a local Ollama server handle few requests at once; API
providers handle more. The machine limit is twice its CPU count, because
workers mostly wait on the network.
"""

from __future__ import annotations

import os

PROVIDER_PARALLEL = {"codex": 2, "claude": 2, "ollama": 1}
DEFAULT_PARALLEL = 6
MACHINE_CAP = 12


def worker_range(provider: str, cpu: int | None = None) -> tuple[int, int]:
    """(lowest, highest) worker count this provider and machine allow."""
    machine = min(MACHINE_CAP, 2 * max(1, cpu or os.cpu_count() or 1))
    return 1, max(1, min(PROVIDER_PARALLEL.get(provider, DEFAULT_PARALLEL), machine))


def parse(setting) -> str | int:
    s = str(setting if setting is not None else "auto").strip().lower()
    if s in ("", "auto"):
        return "auto"
    if s in ("solo", "0"):
        return 0
    try:
        n = int(s)
    except ValueError:
        raise ValueError(f"--workers takes auto, solo or a number, not {setting!r}") from None
    if n < 0:
        raise ValueError("--workers cannot be negative")
    return n


def resolve(setting, provider: str, jobs_per_cycle: int, cpu: int | None = None) -> tuple[int, int, str]:
    """(max_workers, jobs_per_cycle, note) for a --workers setting."""
    value = parse(setting)
    lo, hi = worker_range(provider, cpu)
    if value == 0:
        return 1, 1, "solo: one worker, one job a cycle"
    if value == "auto":
        n = max(lo, min(hi, jobs_per_cycle))
        return n, jobs_per_cycle, f"auto: {n} worker{'s' if n != 1 else ''} (allowed {lo} to {hi})"
    n = max(lo, min(hi, value))
    note = f"{n} worker{'s' if n != 1 else ''}"
    if n != value:
        note += f" ({value} asked; {provider} on this machine allows {lo} to {hi})"
    return n, jobs_per_cycle, note
