"""Persistence and locking reliability: safe pid checks, refresh/eval locks, unique temp writes."""

from __future__ import annotations

import ctypes
import errno
import json
import os
import stat
import sys
import tempfile
import threading
import time
import unittest
from contextlib import contextmanager
from ctypes import wintypes
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run_eval  # noqa: E402
from mycelia import blackboard  # noqa: E402
from mycelia import projects as pj  # noqa: E402


class _FakeFunc:
    def __init__(self, impl):
        self.impl = impl
        self.argtypes = None
        self.restype = None

    def __call__(self, *args):
        return self.impl(*args)


class _FakeKernel32:
    def __init__(self, *, handle=4242, exit_code=259, get_exit_ok=True):
        self.handle = handle
        self.exit_code = exit_code
        self.get_exit_ok = get_exit_ok
        self.open_calls = []
        self.exit_calls = []
        self.close_calls = []
        self.OpenProcess = _FakeFunc(self._open_process)
        self.GetExitCodeProcess = _FakeFunc(self._get_exit_code)
        self.CloseHandle = _FakeFunc(self._close_handle)

    def _open_process(self, access, inherit, pid):
        self.open_calls.append((access, inherit, pid))
        return self.handle

    def _get_exit_code(self, handle, out_ptr):
        self.exit_calls.append(handle)
        if not self.get_exit_ok:
            return 0
        out_ptr._obj.value = self.exit_code
        return 1

    def _close_handle(self, handle):
        self.close_calls.append(handle)
        return 1


@contextmanager
def _win32_env(kernel32, error=0):
    calls = []

    def win_dll(name, **kwargs):
        calls.append((name, kwargs))
        return kernel32

    with mock.patch.object(ctypes, "WinDLL", side_effect=win_dll, create=True), \
         mock.patch.object(ctypes, "get_last_error", lambda: error, create=True), \
         mock.patch.object(os, "name", "nt"), \
         mock.patch.object(os, "kill", side_effect=AssertionError("os.kill used on Windows")) as kill:
        yield calls, kill


def _alive_func(mod):
    return mod._pid_alive if mod is pj else mod.pid_alive


class PidAliveTest(unittest.TestCase):
    def test_windows_dispatch_uses_win32_and_never_os_kill(self):
        for mod in (pj, run_eval):
            with self.subTest(mod=mod.__name__):
                func = _alive_func(mod)
                k32 = _FakeKernel32(exit_code=259)
                with _win32_env(k32) as (calls, kill):
                    self.assertTrue(func(1234))
                self.assertEqual(kill.call_count, 0)
                self.assertEqual(len(calls), 1)
                self.assertEqual(calls[0][0], "kernel32")
                self.assertEqual(k32.open_calls, [(0x1000, False, 1234)])
                self.assertEqual(k32.exit_calls, [4242])
                self.assertEqual(k32.close_calls, [4242])
                self.assertEqual(k32.OpenProcess.argtypes,
                                 [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD])
                self.assertIs(k32.OpenProcess.restype, wintypes.HANDLE)
                self.assertEqual(k32.GetExitCodeProcess.argtypes[0], wintypes.HANDLE)
                self.assertEqual(k32.GetExitCodeProcess.argtypes[1],
                                 ctypes.POINTER(wintypes.DWORD))
                self.assertIs(k32.GetExitCodeProcess.restype, wintypes.BOOL)
                self.assertEqual(k32.CloseHandle.argtypes, [wintypes.HANDLE])
                self.assertIs(k32.CloseHandle.restype, wintypes.BOOL)

                k32 = _FakeKernel32(exit_code=0)
                with _win32_env(k32) as (_calls, kill):
                    self.assertFalse(func(1234))
                self.assertEqual(kill.call_count, 0)
                self.assertEqual(k32.close_calls, [4242])

    def test_windows_access_denied_is_alive(self):
        for mod in (pj, run_eval):
            with self.subTest(mod=mod.__name__):
                func = _alive_func(mod)
                k32 = _FakeKernel32(handle=0)
                with _win32_env(k32, error=5) as (_calls, kill):
                    self.assertTrue(func(999))
                self.assertEqual(kill.call_count, 0)
                self.assertEqual(k32.close_calls, [])

                k32 = _FakeKernel32(handle=0)
                with _win32_env(k32, error=87) as (_calls, kill):
                    self.assertFalse(func(999))
                self.assertEqual(kill.call_count, 0)

                k32 = _FakeKernel32(get_exit_ok=False)
                with _win32_env(k32, error=5) as (_calls, kill):
                    self.assertTrue(func(999))
                self.assertEqual(k32.close_calls, [4242])

                k32 = _FakeKernel32(get_exit_ok=False)
                with _win32_env(k32, error=6) as (_calls, kill):
                    self.assertFalse(func(999))
                self.assertEqual(k32.close_calls, [4242])

    def test_posix_dispatch_uses_os_kill(self):
        for mod in (pj, run_eval):
            func = _alive_func(mod)
            for exc, expected in ((None, True), (ProcessLookupError(), False),
                                  (PermissionError(), True), (OSError(), False)):
                with self.subTest(mod=mod.__name__, expected=expected):
                    def fake_kill(pid, sig, exc=exc):
                        if exc is not None:
                            raise exc
                        return None

                    with mock.patch.object(os, "name", "posix"), \
                         mock.patch.object(os, "kill", side_effect=fake_kill) as kill:
                        self.assertIs(func(4321), expected)
                    kill.assert_called_once_with(4321, 0)


class ProjectLockTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name) / "projects"
        self.base.mkdir()
        self.lock = self.base / ".refresh.lock"

    def test_fresh_empty_lock_is_not_stolen(self):
        self.lock.write_bytes(b"")
        with self.assertRaisesRegex(ValueError, "another project refresh is already in progress"):
            with pj.refresh_lock(self.base):
                pass
        self.assertEqual(self.lock.read_bytes(), b"")
        self.assertEqual([p for p in self.base.iterdir() if ".stale-" in p.name], [])

    def test_create_before_write_window_is_not_stolen(self):
        entered_write = threading.Event()
        proceed_write = threading.Event()
        real_dump = json.dump
        errors = []
        acquired = []

        def slow_dump(obj, fp, *args, **kwargs):
            if isinstance(obj, dict) and "token" in obj:
                entered_write.set()
                self.assertTrue(proceed_write.wait(5))
            return real_dump(obj, fp, *args, **kwargs)

        def holder():
            try:
                with pj.refresh_lock(self.base):
                    acquired.append(True)
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        with mock.patch.object(pj.json, "dump", slow_dump):
            t = threading.Thread(target=holder)
            t.start()
            try:
                self.assertTrue(entered_write.wait(5))
                self.assertTrue(self.lock.exists())
                self.assertEqual(self.lock.read_bytes(), b"")
                with self.assertRaisesRegex(ValueError, "another project refresh is already in progress"):
                    with pj.refresh_lock(self.base):
                        pass
            finally:
                proceed_write.set()
                t.join(5)
        self.assertFalse(t.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(acquired, [True])
        self.assertFalse(self.lock.exists())
        self.assertEqual([p for p in self.base.iterdir() if ".stale-" in p.name], [])

    def test_stale_empty_lock_is_taken_over_with_unique_token(self):
        self.lock.write_bytes(b"")
        old = time.time() - 60
        os.utime(self.lock, (old, old))
        with pj.refresh_lock(self.base) as path:
            held = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(held["pid"], os.getpid())
            self.assertTrue(held.get("token"))
            self.assertTrue(held.get("started"))
        self.assertFalse(self.lock.exists())
        self.assertEqual([p for p in self.base.iterdir() if ".stale-" in p.name], [])

    def test_stale_dead_pid_and_expired_locks_taken_over(self):
        self.lock.write_text(json.dumps({"pid": 12345, "token": "old-token",
                                         "started": pj._now()}), encoding="utf-8")
        with mock.patch.object(pj, "_pid_alive", return_value=False):
            with pj.refresh_lock(self.base) as path:
                held = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(held["pid"], os.getpid())
                self.assertNotEqual(held.get("token"), "old-token")
        self.assertFalse(self.lock.exists())

        self.lock.write_text(json.dumps({"pid": os.getpid(), "token": "old-token",
                                         "started": "2000-01-01T00:00:00Z"}), encoding="utf-8")
        with mock.patch.object(pj, "_pid_alive", return_value=True):
            with pj.refresh_lock(self.base, stale_seconds=60) as path:
                held = json.loads(path.read_text(encoding="utf-8"))
                self.assertNotEqual(held.get("token"), "old-token")
        self.assertFalse(self.lock.exists())

    def test_release_only_removes_owned_lock(self):
        with pj.refresh_lock(self.base) as path:
            other = {"pid": os.getpid(), "token": "not-our-token", "started": pj._now()}
            path.write_text(json.dumps(other), encoding="utf-8")
        self.assertTrue(self.lock.exists())
        self.assertEqual(json.loads(self.lock.read_text(encoding="utf-8")), other)
        self.lock.unlink()

    def test_stale_takeover_does_not_remove_lock_changed_since_inspection(self):
        fresh = json.dumps({"pid": os.getpid(), "token": "fresh", "started": pj._now()}).encode()
        self.lock.write_bytes(fresh)
        self.assertFalse(pj._remove_lock_if_unchanged(self.lock, b"old stale bytes"))
        self.assertEqual(self.lock.read_bytes(), fresh)
        self.assertEqual([p for p in self.base.iterdir() if ".stale-" in p.name], [])

    def test_concurrent_stale_takeover_has_one_winner(self):
        self.lock.write_bytes(b"")
        old = time.time() - 60
        os.utime(self.lock, (old, old))
        n = 4
        barrier = threading.Barrier(n)
        cond = threading.Condition()
        results = []
        thread_errors = []

        def worker():
            try:
                barrier.wait(5)
                try:
                    with pj.refresh_lock(self.base):
                        with cond:
                            results.append("ok")
                            cond.notify_all()
                            if not cond.wait_for(lambda: len(results) == n, timeout=5):
                                raise AssertionError("other workers did not finish")
                except ValueError:
                    with cond:
                        results.append("busy")
                        cond.notify_all()
            except BaseException as exc:  # noqa: BLE001
                with cond:
                    thread_errors.append(exc)
                    results.append("error")
                    cond.notify_all()

        threads = [threading.Thread(target=worker) for _ in range(n)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(15)
        self.assertEqual(thread_errors, [])
        self.assertTrue(all(not t.is_alive() for t in threads))
        self.assertEqual(results.count("ok"), 1, results)
        self.assertEqual(results.count("busy"), n - 1, results)
        self.assertFalse(self.lock.exists())
        self.assertEqual([p for p in self.base.iterdir() if ".stale-" in p.name], [])

    def test_write_uses_unique_temp_files_under_interleaved_writes(self):
        path = self.base / "p" / "project.json"
        real_replace = pj.os.replace
        temps = []
        first_entered = threading.Event()
        release_first = threading.Event()
        errors = []

        def fake_replace(src, dst):
            temps.append(Path(src))
            if len(temps) == 1:
                first_entered.set()
                release_first.wait(5)
            return real_replace(src, dst)

        def first_writer():
            try:
                pj._write(path, {"n": 1})
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        with mock.patch.object(pj.os, "replace", side_effect=fake_replace):
            t = threading.Thread(target=first_writer)
            t.start()
            try:
                self.assertTrue(first_entered.wait(5))
                self.assertTrue(temps[0].exists())
                self.assertEqual(temps[0].parent, path.parent)
                self.assertNotEqual(temps[0].name, "project.json.tmp")
                pj._write(path, {"n": 2})
                self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"n": 2})
            finally:
                release_first.set()
                t.join(5)
        self.assertFalse(t.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(len(temps), 2)
        self.assertNotEqual(temps[0], temps[1])
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"n": 1})
        left = [p for p in path.parent.iterdir() if p.name.endswith(".tmp")]
        self.assertEqual(left, [])


class EvalLockTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.lock = Path(self.tmp.name) / "cfg" / ".lock"

    def tearDown(self):
        run_eval._HELD_LOCKS.pop(run_eval._lock_key(self.lock), None)

    def test_fresh_empty_lock_refused_not_stolen(self):
        self.lock.parent.mkdir(parents=True)
        self.lock.write_bytes(b"")
        with self.assertRaises(run_eval.LockError):
            run_eval.acquire_lock(self.lock)
        self.assertEqual(self.lock.read_bytes(), b"")
        self.assertEqual([p for p in self.lock.parent.iterdir() if ".stale-" in p.name], [])

    def test_create_before_write_window_is_not_stolen(self):
        entered_write = threading.Event()
        proceed_write = threading.Event()
        real_dump = json.dump
        errors = []

        def slow_dump(obj, fp, *args, **kwargs):
            if isinstance(obj, dict) and "token" in obj:
                entered_write.set()
                self.assertTrue(proceed_write.wait(5))
            return real_dump(obj, fp, *args, **kwargs)

        def holder():
            try:
                run_eval.acquire_lock(self.lock)
            except BaseException as exc:  # noqa: BLE001
                errors.append(exc)

        with mock.patch.object(run_eval.json, "dump", slow_dump):
            t = threading.Thread(target=holder)
            t.start()
            try:
                self.assertTrue(entered_write.wait(5))
                self.assertEqual(self.lock.read_bytes(), b"")
                with self.assertRaises(run_eval.LockError):
                    run_eval.acquire_lock(self.lock)
            finally:
                proceed_write.set()
                t.join(5)
        self.assertFalse(t.is_alive())
        self.assertEqual(errors, [])
        held = json.loads(self.lock.read_text(encoding="utf-8"))
        self.assertEqual(held["pid"], os.getpid())
        self.assertTrue(held.get("token"))
        run_eval.release_lock(self.lock)
        self.assertFalse(self.lock.exists())
        self.assertEqual([p for p in self.lock.parent.iterdir() if ".stale-" in p.name], [])

    def test_stale_taken_over_with_token_and_released(self):
        self.lock.parent.mkdir(parents=True)
        self.lock.write_bytes(b"")
        old = time.time() - 60
        os.utime(self.lock, (old, old))
        run_eval.acquire_lock(self.lock)
        held = json.loads(self.lock.read_text(encoding="utf-8"))
        self.assertEqual(held["pid"], os.getpid())
        self.assertTrue(held.get("token"))
        run_eval.release_lock(self.lock)
        self.assertFalse(self.lock.exists())
        self.assertEqual([p for p in self.lock.parent.iterdir() if ".stale-" in p.name], [])

    def test_dead_pid_lock_stale_taken_over(self):
        self.lock.parent.mkdir(parents=True)
        self.lock.write_text(json.dumps({"pid": 43210, "token": "old",
                                         "started": "x"}), encoding="utf-8")
        with mock.patch.object(run_eval, "pid_alive", return_value=False):
            run_eval.acquire_lock(self.lock)
        held = json.loads(self.lock.read_text(encoding="utf-8"))
        self.assertEqual(held["pid"], os.getpid())
        self.assertNotEqual(held.get("token"), "old")
        run_eval.release_lock(self.lock)
        self.assertFalse(self.lock.exists())

    def test_release_only_removes_owned_lock(self):
        run_eval.acquire_lock(self.lock)
        other = {"pid": os.getpid(), "token": "different-token", "started": "x"}
        self.lock.write_text(json.dumps(other), encoding="utf-8")
        run_eval.release_lock(self.lock)
        self.assertTrue(self.lock.exists())
        self.assertEqual(json.loads(self.lock.read_text(encoding="utf-8")), other)
        self.lock.unlink()

    def test_live_lock_refused(self):
        run_eval.acquire_lock(self.lock)
        try:
            with self.assertRaisesRegex(run_eval.LockError, "another run_eval"):
                run_eval.acquire_lock(self.lock)
        finally:
            run_eval.release_lock(self.lock)
        self.assertFalse(self.lock.exists())


class _FakeMsvcrt:
    LK_NBLCK = 2
    LK_UNLCK = 0

    def __init__(self, fail=False):
        self.fail = fail
        self.calls = []

    def locking(self, fd, mode, nbytes):
        self.calls.append((fd, mode, nbytes))
        if self.fail and mode == self.LK_NBLCK:
            raise OSError(errno.EACCES, "file is locked")


class BlackboardLockTest(unittest.TestCase):
    def test_windows_msvcrt_lock_and_unlock_used_when_fcntl_missing(self):
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / "run"
            run.mkdir()
            fake = _FakeMsvcrt()
            real_lseek = os.lseek
            lseek_calls = []

            def spy_lseek(fd, pos, whence):
                lseek_calls.append((fd, pos, whence))
                return real_lseek(fd, pos, whence)

            with mock.patch.object(blackboard, "fcntl", None), \
                 mock.patch.object(blackboard, "msvcrt", fake), \
                 mock.patch.object(os, "lseek", side_effect=spy_lseek):
                bb = blackboard.Blackboard("goal", run)
                try:
                    self.assertTrue(any(mode == fake.LK_NBLCK and n == 1
                                        for _fd, mode, n in fake.calls))
                    self.assertTrue(any(call[1:] == (blackboard._WIN_LOCK_OFFSET, os.SEEK_SET)
                                        for call in lseek_calls))
                finally:
                    bb.close()
                self.assertTrue(any(mode == fake.LK_UNLCK
                                    for _fd, mode, _n in fake.calls))
            # Mandatory lock: a byte inside the log would stop the console reading it.
            self.assertGreater(blackboard._WIN_LOCK_OFFSET,
                               (run / "events.jsonl").stat().st_size)
            self.assertFalse(any(call[1:] == (0, os.SEEK_SET) for call in lseek_calls))

    def test_windows_msvcrt_conflict_refuses_new_and_resume(self):
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / "run"
            run.mkdir()
            fake = _FakeMsvcrt(fail=True)
            with mock.patch.object(blackboard, "fcntl", None), \
                 mock.patch.object(blackboard, "msvcrt", fake):
                with self.assertRaisesRegex(RuntimeError, "in use by another running process"):
                    blackboard.Blackboard("goal", run)
                with self.assertRaisesRegex(RuntimeError, "in use by another running process"):
                    blackboard.Blackboard("", run, resume=True)
            self.assertEqual(sum(1 for _fd, mode, _n in fake.calls if mode == fake.LK_NBLCK), 2)

    @unittest.skipIf(blackboard.fcntl is None, "POSIX flock only")
    def test_posix_conflict_refused_consistently_and_released_on_close(self):
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / "run"
            run.mkdir()
            bb = blackboard.Blackboard("goal", run)
            try:
                with self.assertRaisesRegex(RuntimeError, "in use by another running process"):
                    blackboard.Blackboard("goal", run)
                with self.assertRaisesRegex(RuntimeError, "in use by another running process"):
                    blackboard.Blackboard("", run, resume=True)
            finally:
                bb.close()
            replayed = blackboard.Blackboard("", run, resume=True)
            replayed.close()

    @unittest.skipIf(blackboard.fcntl is None, "POSIX flock only")
    def test_filesystem_without_flock_still_runs(self):
        with tempfile.TemporaryDirectory() as td:
            with mock.patch.object(blackboard.fcntl, "flock",
                                   side_effect=OSError(errno.ENOTSUP, "not supported")):
                blackboard.Blackboard("goal", Path(td) / "run").close()


class AtomicWriteTest(unittest.TestCase):
    def writers(self):
        return ((pj._write, {"n": 1}), (run_eval.write_json_atomic, {"n": 1}),
                (blackboard.Blackboard._atomic_write, "text"))

    @unittest.skipIf(os.name == "nt", "POSIX permissions")
    def test_written_files_keep_umask_permissions(self):
        old = os.umask(0o022)
        try:
            with tempfile.TemporaryDirectory() as td:
                for i, (write, value) in enumerate(self.writers()):
                    path = Path(td) / f"{i}.json"
                    write(path, value)
                    self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o644)
        finally:
            os.umask(old)

    def test_failed_replace_leaves_no_temp_file(self):
        with tempfile.TemporaryDirectory() as td:
            for write, value in self.writers():
                with mock.patch.object(os, "replace", side_effect=OSError("disk")), \
                     mock.patch.object(Path, "replace", side_effect=OSError("disk")):
                    with self.assertRaises(OSError):
                        write(Path(td) / "x.json", value)
                self.assertEqual(list(Path(td).iterdir()), [])


class ProjectIdTest(unittest.TestCase):
    def test_same_slug_questions_stay_separate_and_are_found_again(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            goals = ["first?", "second?", "third?"]
            made = [pj.create(base, g, target="T", disease="D" * 70)["id"] for g in goals]
            self.assertEqual(len(set(made)), 3)
            again = [pj.create(base, g, target="T", disease="D" * 70)["id"] for g in goals]
            self.assertEqual(again, made)
            self.assertEqual([pj.load(base, i)["goal"] for i in made], goals)


class GuardTest(unittest.TestCase):
    def test_stale_guard_is_taken_over_but_a_replaced_one_is_kept(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / ".refresh.lock"
            guard = path.with_name(path.name + ".guard")
            guard.write_bytes(b"old")
            old = time.time() - 60
            os.utime(guard, (old, old))
            stale = pj._read_lock(guard)
            guard.write_bytes(b"new holder")
            # The first look still sees the stale guard another waiter just replaced.
            with mock.patch.object(pj, "_read_lock", return_value=stale):
                self.assertIsNone(pj._acquire_guard(path, timeout=0.05))
            self.assertEqual(guard.read_bytes(), b"new holder")
            os.utime(guard, (old, old))
            self.assertEqual(pj._acquire_guard(path), guard)
            pj._release_guard(guard)

    def test_windows_delete_pending_guard_is_retried(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / ".refresh.lock"
            real_open = os.open
            seen = []

            def flaky(*args, **kwargs):
                seen.append(1)
                if len(seen) == 1:
                    raise PermissionError(errno.EACCES, "delete pending")
                return real_open(*args, **kwargs)

            with mock.patch.object(pj.os, "name", "nt"), \
                 mock.patch.object(pj.os, "open", side_effect=flaky):
                guard = pj._acquire_guard(path)
            self.assertTrue(guard.exists())
            self.assertEqual(len(seen), 2)

    @unittest.skipIf(os.name == "nt", "POSIX os.kill")
    def test_oversized_pid_is_not_alive(self):
        self.assertFalse(pj._pid_alive(10 ** 30))
        self.assertFalse(run_eval.pid_alive(10 ** 30))


if __name__ == "__main__":
    unittest.main()
