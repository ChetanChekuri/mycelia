"""Local project history: one folder per question, versioned briefs, reviewer notes.

Everything stays on this computer, in plain files:

    projects/<slug>/project.json      title, goal, target, disease, versions, notes
    projects/<slug>/briefs/v<n>.json  each saved evidence brief, never rewritten

A refresh is a new run of the same question. Saving its brief adds the next
version and records what changed by evidence id against the version before.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import evidence_brief

_lock = threading.Lock()
_LOCK_GRACE_SECONDS = 5.0


def root(run_root: Path) -> Path:
    env = os.environ.get("MYCELIA_PROJECTS")
    return Path(env) if env else Path(run_root).resolve().parent / "projects"


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")[:60].strip("-")
    return s or "project"


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


DEFAULT_INTERVAL_DAYS = 7


def _parse_ts(value) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.strptime(str(value), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _fmt_ts(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _add_days(value: str, days: int) -> str:
    dt = _parse_ts(value)
    return _fmt_ts(dt + timedelta(days=int(days))) if dt else ""


def _watch(p: dict) -> dict:
    """Normalized watch metadata for a project (defaults for older projects)."""
    raw = p.get("watch") if isinstance(p.get("watch"), dict) else {}
    try:
        interval = max(1, min(365, int(raw.get("interval_days", DEFAULT_INTERVAL_DAYS))))
    except (TypeError, ValueError):
        interval = DEFAULT_INTERVAL_DAYS
    enabled = bool(raw.get("enabled", True))
    versions = p.get("versions") or []
    last = str(raw.get("last_checked") or (versions[-1].get("made_at", "") if versions else "") or "")
    next_due = str(raw.get("next_due") or "")
    if not next_due:
        next_due = _add_days(last, interval) if last else str(p.get("created") or "")
    return {"enabled": enabled, "interval_days": interval,
            "last_checked": last, "next_due": next_due}


def _is_due(watch: dict, now: datetime, *, due_days: int | None = None) -> bool:
    if not watch.get("enabled"):
        return False
    base = _parse_ts(watch.get("last_checked")) or _parse_ts(watch.get("next_due"))
    if due_days is not None:
        if base is None:
            return True
        return now >= base + timedelta(days=int(due_days))
    due = _parse_ts(watch.get("next_due"))
    return True if due is None else now >= due


def _write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    # open("x"), not mkstemp: the file keeps the user's normal permissions.
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    try:
        with open(tmp, "x", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def _dir(base: Path, pid: str) -> Path:
    if not re.fullmatch(r"[a-z0-9-]{1,60}", pid or ""):
        raise ValueError("unknown project")
    return base / pid


def load(base: Path, pid: str) -> dict:
    path = _dir(base, pid) / "project.json"
    if not path.is_file():
        raise ValueError("unknown project")
    p = json.loads(path.read_text(encoding="utf-8"))
    p["watch"] = _watch(p)
    return p


def _row(p: dict, now: datetime | None = None, due_days: int | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    watch = _watch(p)
    versions = p.get("versions") or []
    last = versions[-1] if versions else {}
    changes = last.get("changes") if isinstance(last.get("changes"), dict) else None
    alerts = (changes or {}).get("alerts") or []
    row = {
        "id": p.get("id", ""), "title": p.get("title", ""), "goal": p.get("goal", ""),
        "target": p.get("target", ""), "disease": p.get("disease", ""),
        "versions": len(versions), "updated": p.get("updated", ""),
        "answer": last.get("answer", ""), "reviewed": last.get("review_status", "not reviewed"),
        "last_checked": watch["last_checked"], "next_due": watch["next_due"],
        "interval_days": watch["interval_days"], "enabled": watch["enabled"],
        "watch": dict(watch),
        "due": _is_due(watch, now, due_days=due_days),
        "changes": changes, "alerts": alerts, "alert_count": len(alerts),
        "change_summary": (changes or {}).get("summary") or "",
    }
    return row


def list_all(base: Path) -> list[dict]:
    if not base.is_dir():
        return []
    out = []
    now = datetime.now(timezone.utc)
    for d in base.iterdir():
        try:
            p = json.loads((d / "project.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        out.append(_row(p, now))
    return sorted(out, key=lambda p: p["updated"], reverse=True)


def watchlist(base: Path, *, now: datetime | None = None, due_days: int | None = None,
              limit: int | None = None) -> list[dict]:
    """All projects with watch status, due items first and newest change first."""
    now = now or datetime.now(timezone.utc)
    rows = list_all(base)
    rows = [_row(load(base, r["id"]), now, due_days=due_days) for r in rows]
    due = [r for r in rows if r["due"]]
    rest = [r for r in rows if not r["due"]]
    due.sort(key=lambda r: r.get("last_checked") or "", reverse=False)
    rest.sort(key=lambda r: r.get("updated") or "", reverse=True)
    out = due + rest
    return out[:limit] if limit else out


def due_projects(base: Path, *, now: datetime | None = None, due_days: int | None = None,
                 limit: int | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    rows = [r for r in watchlist(base, now=now, due_days=due_days) if r["due"]]
    return rows[:limit] if limit else rows


def set_watch(base: Path, pid: str, *, interval_days: int | None = None,
              enabled: bool | None = None) -> dict:
    if interval_days is not None:
        if isinstance(interval_days, bool) or not isinstance(interval_days, int) or not 1 <= interval_days <= 365:
            raise ValueError("watch interval must be a whole number of days from 1 to 365")
    with _lock:
        p = load(base, pid)
        w = _watch(p)
        if interval_days is not None:
            w["interval_days"] = interval_days
        if enabled is not None:
            w["enabled"] = bool(enabled)
        w["next_due"] = (_add_days(w["last_checked"], w["interval_days"])
                         if w["last_checked"] else str(p.get("created") or _now()))
        p["watch"] = w
        _write(_dir(base, pid) / "project.json", p)
        return load(base, pid)


def create(base: Path, goal: str, *, target: str = "", disease: str = "", title: str = "") -> dict:
    """The project for this question, made if it does not exist yet."""
    goal = " ".join(str(goal or "").split())
    if not goal:
        raise ValueError("a project needs a question")
    title = title or (f"{target} in {disease}" if target and disease else goal)
    pid = slug(f"{target}-{disease}" if target and disease else goal)
    with _lock:
        # A second question with the same slug gets a suffix from its own text,
        # so it is found again later and never overwrites another project.
        digest = hashlib.sha256(goal.encode("utf-8")).hexdigest()
        for candidate in (pid, f"{pid[:51]}-{digest[:8]}", digest[:60]):
            path = base / candidate / "project.json"
            if not path.is_file():
                pid = candidate
                break
            p = json.loads(path.read_text(encoding="utf-8"))
            if p.get("goal") == goal:
                p["watch"] = _watch(p)
                return p
        else:
            raise ValueError("could not find a free project id for this question")
        created = _now()
        p = {"id": pid, "title": title, "goal": goal, "target": target, "disease": disease,
             "created": created, "updated": created, "versions": [], "notes": [],
             "watch": {"enabled": True, "interval_days": DEFAULT_INTERVAL_DAYS,
                       "last_checked": "", "next_due": created}}
        _write(base / pid / "project.json", p)
        return load(base, pid)


def save_version(base: Path, pid: str, run_dir: Path) -> dict:
    """Save the brief of a finished run as the project's next version."""
    brief = evidence_brief.from_run(run_dir)
    with _lock:
        p = load(base, pid)
        if any(v["run"] == brief["run"] for v in p["versions"]):
            raise ValueError(f"run {brief['run']} is already saved in this project")
        n = len(p["versions"]) + 1
        prev = None
        if p["versions"]:
            prev = json.loads((_dir(base, pid) / "briefs" / f"v{n - 1}.json").read_text(encoding="utf-8"))
        brief["version"] = n
        brief["project"] = pid
        if prev is not None:
            brief["changes"] = evidence_brief.enrich_changes(prev, brief, evidence_brief.diff(prev, brief))
        _write(_dir(base, pid) / "briefs" / f"v{n}.json", brief)
        p["versions"].append({"v": n, "run": brief["run"], "made_at": brief["made_at"], "mode": brief["mode"],
                              "answer": brief["decision"]["answer"], "review_status": "not reviewed",
                              "changes": brief.get("changes")})
        watch = _watch(p)
        watch["last_checked"] = brief.get("made_at") or _now()
        watch["next_due"] = _add_days(watch["last_checked"], watch["interval_days"])
        p["watch"] = watch
        p["updated"] = _now()
        _write(_dir(base, pid) / "project.json", p)
        return p["versions"][-1]


def brief(base: Path, pid: str, v: int | None = None) -> dict:
    """One saved version, with the project's reviewer notes for it filled in."""
    p = load(base, pid)
    if not p["versions"]:
        raise ValueError("this project has no saved brief yet")
    v = v or p["versions"][-1]["v"]
    entry = next((x for x in p["versions"] if x["v"] == v), None)
    if entry is None:
        raise ValueError(f"no version {v}")
    b = json.loads((_dir(base, pid) / "briefs" / f"v{v}.json").read_text(encoding="utf-8"))
    b["review"] = {"status": entry.get("review_status", "not reviewed"),
                   "notes": [n for n in p["notes"] if n.get("version") == v]}
    return b


REVIEW_STATES = ("not reviewed", "in review", "reviewed", "needs changes")


def add_note(base: Path, pid: str, text: str, *, version: int | None = None, evidence_id: str = "",
             author: str = "", status: str = "") -> dict:
    """A reviewer note on a version, optionally on one evidence id, optionally setting the review status."""
    text = str(text or "").strip()[:4000]
    if not text and not status:
        raise ValueError("a note needs text")
    if status and status not in REVIEW_STATES:
        raise ValueError(f"review status must be one of: {', '.join(REVIEW_STATES)}")
    with _lock:
        p = load(base, pid)
        if not p["versions"]:
            raise ValueError("save a brief before adding notes")
        version = version or p["versions"][-1]["v"]
        entry = next((x for x in p["versions"] if x["v"] == version), None)
        if entry is None:
            raise ValueError(f"no version {version}")
        if evidence_id:
            b = json.loads((_dir(base, pid) / "briefs" / f"v{version}.json").read_text(encoding="utf-8"))
            if evidence_id not in {e["id"] for e in b["appendix"]}:
                raise ValueError(f"{evidence_id} is not in version {version}")
        note = {"at": _now(), "author": str(author or "")[:80], "text": text, "version": version,
                "evidence_id": evidence_id, "status": status}
        if text:
            p["notes"].append(note)
        if status:
            entry["review_status"] = status
        p["updated"] = _now()
        _write(_dir(base, pid) / "project.json", p)
        return note


# ------------------------------------------------------------ refresh lock

from contextlib import contextmanager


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
        # Access denied still means the process exists (owned by another user).
        return last_error() == ERROR_ACCESS_DENIED
    try:
        # A process that has exited can still be opened while another handle
        # to it is held, so ask for its exit code (259 means still running).
        code = wintypes.DWORD()
        if not get_exit_code(handle, ctypes.byref(code)):
            return last_error() == ERROR_ACCESS_DENIED
        return code.value == STILL_ACTIVE
    finally:
        close_handle(handle)


def _pid_alive(pid: int) -> bool:
    if os.name == "nt":
        return _windows_pid_alive(pid)
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except (OSError, OverflowError):  # OverflowError: a corrupt, oversized pid
        return False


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


def _lock_is_stale(raw: bytes, st: os.stat_result, stale_seconds: int) -> tuple[bool, int | None, dict]:
    pid, _token, held = _lock_info(raw)
    if pid is not None:
        if not _pid_alive(pid):
            return True, pid, held
        started = _parse_ts(held.get("started"))
        if started is not None and (datetime.now(timezone.utc) - started).total_seconds() > stale_seconds:
            return True, pid, held
        return False, pid, held
    # Empty or half-written lock: another process may have just created it.
    age = time.time() - st.st_mtime
    return age > _LOCK_GRACE_SECONDS, None, held


def _remove_lock_if_unchanged(path: Path, expected_raw: bytes) -> bool:
    """Remove a lock only if its bytes still match what was inspected.

    Moving the lock to a unique tombstone first narrows the window in which a
    freshly-acquired lock could be deleted; if the bytes changed, put it back.
    """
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
        # A different lock replaced the one inspected. Restore it without
        # clobbering any even-newer lock at the same path.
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
            raw, st = _read_lock(guard)
            # Compare before removing: another waiter may have replaced it already.
            if raw is not None and time.time() - st.st_mtime > stale_after:
                _remove_lock_if_unchanged(guard, raw)
        except PermissionError:
            # Windows reports a guard that is still being deleted this way.
            if os.name != "nt" or time.monotonic() >= deadline:
                raise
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


@contextmanager
def refresh_lock(base: Path, *, stale_seconds: int = 6 * 3600):
    """One project refresh at a time per projects folder. Writes are atomic."""
    base.mkdir(parents=True, exist_ok=True)
    path = base / ".refresh.lock"
    token = secrets.token_hex(16)
    payload = {"pid": os.getpid(), "token": token, "started": _now()}
    for _ in range(3):
        guard = _acquire_guard(path)
        if guard is None:
            raise ValueError("another project refresh is already in progress")
        fd = None
        try:
            try:
                fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                raw, st = _read_lock(path)
                if raw is None or st is None:
                    continue
                stale, _pid, _held = _lock_is_stale(raw, st, stale_seconds)
                if not stale:
                    raise ValueError("another project refresh is already in progress")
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
                path.unlink()
            except OSError:
                pass
            raise
        break
    else:
        raise ValueError("could not acquire the project refresh lock")
    try:
        yield path
    finally:
        guard = _acquire_guard(path)
        try:
            raw, _st = _read_lock(path)
            if raw is not None:
                pid, held_token, _held = _lock_info(raw)
                if pid == os.getpid() and held_token == token:
                    _remove_lock_if_unchanged(path, raw)
        finally:
            _release_guard(guard)
