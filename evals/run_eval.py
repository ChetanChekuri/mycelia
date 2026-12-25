#!/usr/bin/env python3
"""Run Mycelia (or a baseline) on each eval item, one identified attempt at a time. Stdlib only.

Layout: <out>/<config key>/<item id>/r<k>/attempt-<n>/ (manifest.json, runner.log,
and the mycelia run dir; for --mode no_tools or plain_agent, events.jsonl directly). <out>/<config key>/config.json holds the full config.
The config key is a short hash of dataset, provider, model, effort, cycles,
budget, harness version (git commit + dirty flag) and mode, so several
configurations share one --out without colliding.

A case slot (item, repeat) with a successful attempt is skipped on rerun; any
other slot gets attempt n+1. Attempts are never deleted or overwritten.
Success = run_stop with failed false AND a conclusion event not "skipped".
--provider mock needs no API key but still calls public databases.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import score  # noqa: E402

BASELINE_MODES = ("no_tools", "plain_agent")
RUNNABLE_MODES = ("mycelia",) + BASELINE_MODES
_LOCK_GRACE_SECONDS = 5.0
_HELD_LOCKS: dict[str, str] = {}


class LockError(RuntimeError):
    pass


def is_done(item_dir: Path) -> bool:
    """Legacy check: a run that finished without failing. Kept for old folders."""
    for ev in sorted(item_dir.glob("*/events.jsonl")):
        try:
            lines = ev.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            if '"kind": "run_stop"' in line:
                try:
                    if not json.loads(line).get("failed"):
                        return True
                except json.JSONDecodeError:
                    pass
    return False


def build_cmd(goal: str, provider: str, cycles: int, budget: float, run_dir: Path,
              model: str | None = None, effort: str | None = None,
              mode: str = "mycelia", steps: int | None = None,
              *, jobs: int | None = None, workers: int | None = None,
              stall_cycles: int | None = None, induce_every: int | None = None,
              no_falsify: bool = False) -> list[str]:
    if mode in BASELINE_MODES:
        cmd = [sys.executable, "-m", "evals.baselines", "--mode", mode, "--provider", provider,
               "--budget", str(budget), "--out", str(run_dir)]
        if model:
            cmd += ["--model", model]
        if effort:
            cmd += ["--effort", effort]
        if mode == "plain_agent" and steps:
            cmd += ["--steps", str(steps)]
        return cmd + [goal]
    cmd = [sys.executable, "-m", "mycelia", "--provider", provider, "--cycles", str(cycles),
           "--budget", str(budget), "--run-dir", str(run_dir), "--no-color", "--plain"]
    if model:
        cmd += ["--model", model]
    if effort:
        cmd += ["--effort", effort]
    for flag, value in (("--jobs", jobs), ("--workers", workers), ("--steps", steps),
                        ("--stall-cycles", stall_cycles), ("--induce-every", induce_every)):
        if value is not None:
            cmd += [flag, str(value)]
    if no_falsify:
        cmd.append("--no-falsify")
    return cmd + [goal]


def select(items: list[dict], only: list[str] | None, limit: int | None) -> list[dict]:
    if only:
        wanted = set(only)
        unknown = wanted - {i["id"] for i in items}
        if unknown:
            raise SystemExit(f"unknown ids: {sorted(unknown)}")
        items = [i for i in items if i["id"] in wanted]
    return items[:limit] if limit else items


# ---- identity -------------------------------------------------------------

def git_info() -> dict:
    """Harness version: git commit of the repo and a dirty flag."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", timeout=30)
    try:
        commit = git("rev-parse", "HEAD")
        if commit.returncode != 0:
            return {"commit": "unknown", "dirty": False}
        dirty = bool(git("status", "--porcelain").stdout.strip())
        return {"commit": commit.stdout.strip(), "dirty": dirty}
    except (OSError, subprocess.SubprocessError):
        return {"commit": "unknown", "dirty": False}


def make_config(items_path: Path, a) -> dict:
    cfg = {
        "dataset": {"name": items_path.stem,
                    "sha256": hashlib.sha256(items_path.read_bytes()).hexdigest()},
        "provider": a.provider, "model": a.model, "effort": a.effort,
        # cycles do not apply to the baselines; keep them out of their identity
        "cycles": None if a.mode in BASELINE_MODES else a.cycles, "budget": a.budget,
        "harness": git_info(), "mode": a.mode,
    }
    if a.mode == "plain_agent":
        cfg["steps"] = a.steps if a.steps is not None else 8
    elif a.mode == "mycelia":
        for key in ("jobs", "workers", "steps", "stall_cycles", "induce_every"):
            val = getattr(a, key, None)
            if val is not None:
                cfg[key] = val
        if getattr(a, "no_falsify", False):
            cfg["no_falsify"] = True
    return cfg


def config_key(config: dict) -> str:
    blob = json.dumps(config, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]


# ---- files ----------------------------------------------------------------

def write_json_atomic(path: Path, obj) -> None:
    """Write a unique temp file in the same dir, then os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def next_attempt(slot: Path) -> int:
    dirs = score.attempt_dirs(slot)
    return int(dirs[-1].name.split("-")[1]) + 1 if dirs else 1


def slot_has_success(slot: Path) -> bool:
    return any(score.attempt_status(d) == "success" for d in score.attempt_dirs(slot))


# ---- lock -----------------------------------------------------------------

def _windows_pid_alive(pid: int) -> bool:
    """Windows liveness check through Win32, never os.kill(pid, 0)."""
    import ctypes
    from ctypes import wintypes

    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    STILL_ACTIVE = 259
    ERROR_ACCESS_DENIED = 5

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    open_process = kernel32.OpenProcess
    open_process.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    open_process.restype = wintypes.HANDLE
    get_exit_code = kernel32.GetExitCodeProcess
    get_exit_code.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    get_exit_code.restype = wintypes.BOOL
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = [wintypes.HANDLE]
    close_handle.restype = wintypes.BOOL

    def last_error() -> int:
        getter = getattr(ctypes, "get_last_error", None)
        return int(getter()) if getter is not None else 0

    handle = open_process(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
    if not handle:
        return last_error() == ERROR_ACCESS_DENIED
    try:
        code = wintypes.DWORD()
        if not get_exit_code(handle, ctypes.byref(code)):
            return last_error() == ERROR_ACCESS_DENIED
        return code.value == STILL_ACTIVE
    finally:
        close_handle(handle)


def pid_alive(pid: int) -> bool:
    if os.name == "nt":
        return _windows_pid_alive(pid)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True  # exists, owned by someone else
    except OSError:
        return False
    return True


def _read_lock(path: Path):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
            st = os.fstat(fh.fileno())
        return raw, st
    except OSError:
        return None, None


def _lock_info(raw: bytes) -> tuple[int | None, str, dict]:
    try:
        held = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None, "", {}
    if not isinstance(held, dict):
        return None, "", {}
    token = held.get("token") if isinstance(held.get("token"), str) else ""
    pid = None
    try:
        candidate = int(held.get("pid"))
        if candidate > 0:
            pid = candidate
    except (TypeError, ValueError):
        pass
    return pid, token, held


def _lock_key(path: Path) -> str:
    return os.path.abspath(os.fspath(path))


def _acquire_guard(path: Path, *, timeout: float = 2.0, stale_after: float = 30.0) -> Path | None:
    """Short-lived guard that serializes lock state changes between processes."""
    guard = path.with_name(path.name + ".guard")
    deadline = time.monotonic() + timeout
    while True:
        try:
            fd = os.open(str(guard), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            try:
                os.write(fd, f"{os.getpid()} {time.time()}".encode("ascii"))
            finally:
                os.close(fd)
            return guard
        except FileExistsError:
            try:
                st = guard.stat()
                if time.time() - st.st_mtime > stale_after:
                    try:
                        guard.unlink()
                    except FileNotFoundError:
                        pass
                    continue
            except FileNotFoundError:
                continue
            if time.monotonic() >= deadline:
                return None
            time.sleep(0.01)


def _release_guard(guard: Path | None) -> None:
    if guard is None:
        return
    try:
        guard.unlink()
    except OSError:
        pass


def _remove_lock_if_unchanged(path: Path, expected_raw: bytes) -> bool:
    """Remove a lock only if its bytes still match what was inspected."""
    tomb = path.with_name(f"{path.name}.stale-{os.getpid()}-{secrets.token_hex(4)}")
    try:
        os.replace(path, tomb)
    except OSError:
        return False
    try:
        actual = tomb.read_bytes()
    except OSError:
        actual = None
    if actual != expected_raw:
        try:
            os.link(tomb, path)
        except FileExistsError:
            pass
        except OSError:
            if not path.exists():
                try:
                    os.replace(tomb, path)
                except OSError:
                    pass
        try:
            tomb.unlink()
        except OSError:
            pass
        return False
    try:
        tomb.unlink()
    except OSError:
        pass
    return True


def acquire_lock(path: Path) -> None:
    """Exclusive create of path with pid, ownership token and start time. Takes over a stale lock."""
    path.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(16)
    payload = {"pid": os.getpid(), "token": token, "started": now_iso()}
    for _ in range(3):
        guard = _acquire_guard(path)
        if guard is None:
            raise LockError(f"another run_eval is writing {path.parent}. Wait for it or stop it.")
        fd = None
        try:
            try:
                fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                raw, st = _read_lock(path)
                if raw is None or st is None:
                    continue
                pid, _held_token, held = _lock_info(raw)
                if pid is not None:
                    if pid_alive(pid):
                        raise LockError(f"another run_eval (pid {pid}, started {held.get('started')}) "
                                        f"is writing {path.parent}. Wait for it or stop it.")
                else:
                    # Empty or half-written lock: allow the creator a moment to finish writing.
                    if (time.time() - st.st_mtime) <= _LOCK_GRACE_SECONDS:
                        raise LockError(f"another run_eval is writing {path.parent}. "
                                        f"Wait for it or stop it.")
                print(f"stale lock {path} (pid {pid} not running): taking over")
                _remove_lock_if_unchanged(path, raw)
                continue
        finally:
            _release_guard(guard)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(payload, fh)
                fh.flush()
                os.fsync(fh.fileno())
        except BaseException:
            try:
                os.unlink(path)
            except OSError:
                pass
            raise
        _HELD_LOCKS[_lock_key(path)] = token
        return
    raise LockError(f"could not take lock {path}")


def release_lock(path: Path) -> None:
    token = _HELD_LOCKS.pop(_lock_key(path), None)
    if token is None:
        return
    guard = _acquire_guard(path)
    try:
        raw, _st = _read_lock(path)
        if raw is None:
            return
        pid, held_token, _held = _lock_info(raw)
        if pid != os.getpid() or held_token != token:
            return
        _remove_lock_if_unchanged(path, raw)
    finally:
        _release_guard(guard)


# ---- the one patchable subprocess call -------------------------------------

def run_command(cmd: list[str], log_path: Path, timeout: int):
    """Run mycelia, log to log_path. Returns the return code, or "timeout"."""
    try:
        with log_path.open("w", encoding="utf-8") as log:
            return subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                  stdin=subprocess.DEVNULL, timeout=timeout).returncode
    except subprocess.TimeoutExpired:
        return "timeout"


def run_attempt(it: dict, key: str, repeat: int, attempt: int, adir: Path, a) -> str:
    """Manifest first, run, then final manifest. Returns the final status."""
    manifest = {"config_key": key, "item_id": it["id"], "question": it["goal"],
                "attempt": attempt, "repeat": repeat, "started_at": now_iso(),
                "status": "running"}
    adir.mkdir(parents=True, exist_ok=False)
    write_json_atomic(adir / "manifest.json", manifest)
    cmd = build_cmd(it["goal"], a.provider, a.cycles, a.budget, adir, a.model, a.effort,
                    a.mode, a.steps, jobs=a.jobs, workers=a.workers,
                    stall_cycles=a.stall_cycles, induce_every=a.induce_every,
                    no_falsify=a.no_falsify)
    t0 = time.time()
    try:
        rc = run_command(cmd, adir / "runner.log", a.timeout)
    except Exception as exc:  # noqa: BLE001 (record any launch failure as a crash)
        rc = f"error: {type(exc).__name__}: {exc}"
    secs = round(time.time() - t0, 1)
    rd = score.find_events_dir(adir)
    events = score.read_jsonl(rd / "events.jsonl") if rd else []
    status = score.classify_attempt(events, score._read_text(adir / "runner.log"), rc)
    manifest.update({"status": status, "returncode": rc, "seconds": secs,
                     "finished_at": now_iso(), "mycelia_run_dir": str(rd) if rd else None})
    write_json_atomic(adir / "manifest.json", manifest)
    print(f"     {status} rc={rc} {secs:.0f}s")
    return status


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--items", type=Path, default=HERE / "target_id_v1.jsonl")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--provider", default="mock")
    ap.add_argument("--model", help="passed to mycelia as --model when given")
    ap.add_argument("--effort", help="passed to mycelia as --effort when given")
    ap.add_argument("--mode", default="mycelia",
                    help="mycelia | plain_agent (same tools, simple loop) | no_tools (from memory)")
    ap.add_argument("--cycles", type=int, default=3, help="mycelia mode only")
    ap.add_argument("--steps", type=int, default=None,
                    help="plain_agent: max model calls (default 8); mycelia: max tool calls per job")
    ap.add_argument("--budget", type=float, default=0.5, help="USD per item")
    ap.add_argument("--repeats", type=int, default=1, help="independent repeats per item (r0..rN-1)")
    ap.add_argument("--limit", type=int, help="start at most N attempts")
    ap.add_argument("--only", help="comma-separated item ids")
    ap.add_argument("--timeout", type=int, default=1800, help="seconds per item")
    ap.add_argument("--force", action="store_true",
                    help="start a new attempt even where a success exists (never deletes)")
    ap.add_argument("--dry-run", action="store_true", help="print key, layout, commands; run nothing")
    ap.add_argument("--jobs", type=int, help="mycelia: jobs per cycle override")
    ap.add_argument("--workers", type=int, help="mycelia: worker override")
    ap.add_argument("--stall-cycles", type=int, help="mycelia: stall-cycle override")
    ap.add_argument("--induce-every", type=int, help="mycelia: skill-induction interval override")
    ap.add_argument("--no-falsify", action="store_true", help="mycelia: disable redteam pass (ablation)")
    a = ap.parse_args(argv)

    if a.mode not in RUNNABLE_MODES:
        print(f"unknown mode '{a.mode}'; runnable: {', '.join(RUNNABLE_MODES)}", file=sys.stderr)
        return 2
    if a.steps is not None and a.steps < 1:
        print("--steps must be at least 1", file=sys.stderr)
        return 2
    if a.repeats < 1:
        print("--repeats must be at least 1", file=sys.stderr)
        return 2

    items = [json.loads(l) for l in a.items.read_text(encoding="utf-8").splitlines() if l.strip()]
    items = select(items, a.only.split(",") if a.only else None, None)
    config = make_config(a.items, a)
    key = config_key(config)
    cfg_dir = a.out / key
    print(f"config {key}: {json.dumps(config, sort_keys=True)}")
    print(f"layout {cfg_dir}/<item id>/r<k>/attempt-<n>/")

    lock = cfg_dir / ".lock"
    if not a.dry_run:
        try:
            acquire_lock(lock)
        except LockError as exc:
            print(str(exc), file=sys.stderr)
            return 2
    try:
        if not a.dry_run and not (cfg_dir / "config.json").exists():
            write_json_atomic(cfg_dir / "config.json",
                              {"key": key, "config": config, "created_at": now_iso()})
        started = 0
        for it in items:
            for r in range(a.repeats):
                slot = cfg_dir / it["id"] / f"r{r}"
                if not a.force and slot_has_success(slot):
                    print(f"skip {it['id']}/r{r} (success)")
                    continue
                if a.limit and started >= a.limit:
                    return 0
                n = next_attempt(slot)
                adir = slot / f"attempt-{n}"
                print(f"run  {it['id']}/r{r}/attempt-{n}: {it['goal']}")
                if a.dry_run:
                    print("     " + " ".join(build_cmd(
                        it["goal"], a.provider, a.cycles, a.budget, adir,
                        a.model, a.effort, a.mode, a.steps, jobs=a.jobs,
                        workers=a.workers, stall_cycles=a.stall_cycles,
                        induce_every=a.induce_every, no_falsify=a.no_falsify)))
                    started += 1
                    continue
                status = run_attempt(it, key, r, n, adir, a)
                started += 1
                if status == "quota":
                    print("usage or rate limit hit: stopping. Rerun later with the same flags to resume.")
                    return 0
        return 0
    finally:
        if not a.dry_run:
            release_lock(lock)


if __name__ == "__main__":
    raise SystemExit(main())
