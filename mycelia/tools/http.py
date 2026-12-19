"""Shared HTTP for the data tools. Stdlib only.

Public biomedical APIs are rate-limited and occasionally flaky (Europe PMC
returns a 503 roughly whenever it feels like it). Everything goes through here
so that caching, retry, backoff and polite rate limiting happen once.
"""

from __future__ import annotations

import hashlib
import json
import os
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "mycelia/0.1 (research harness; contact: set MYCELIA_CONTACT)"

_CACHE_DIR = Path(".cache/http")
_cache_enabled = True

# Per-host minimum interval between requests, in seconds. NCBI asks for <=3/s
# without a key; the rest are generous but we stay polite.
_RATE: dict[str, float] = {
    "eutils.ncbi.nlm.nih.gov": 0.4,
    "pubchem.ncbi.nlm.nih.gov": 0.25,
    "www.ebi.ac.uk": 0.2,
    "rest.uniprot.org": 0.15,
    "api.platform.opentargets.org": 0.2,
    "clinicaltrials.gov": 0.2,
    "data.rcsb.org": 0.15,
    "alphafold.ebi.ac.uk": 0.15,
    "api.biorxiv.org": 0.3,
    "api.fda.gov": 0.3,
    "www.proteinatlas.org": 0.4,
    "string-db.org": 0.3,
    "reactome.org": 0.3,
    "www.ncbi.nlm.nih.gov": 0.4,
}
_DEFAULT_RATE = 0.2

_last_hit: dict[str, float] = {}
_host_locks: dict[str, threading.Lock] = {}
_rate_lock = threading.Lock()


class HttpError(RuntimeError):
    pass


_ssl_context: ssl.SSLContext | None = None
_ssl_lock = threading.Lock()


def _macos_roots() -> str:
    """PEM roots from the macOS keychains, which the OS trusts but some Python
    builds (python.org, uv, pyenv) do not read. Empty if unavailable."""
    pem = []
    for keychain in ("/System/Library/Keychains/SystemRootCertificates.keychain",
                     "/Library/Keychains/System.keychain"):
        try:
            out = subprocess.run(["/usr/bin/security", "find-certificate", "-a", "-p", keychain],
                                 capture_output=True, timeout=15, check=False)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if out.returncode == 0:
            pem.append(out.stdout.decode("ascii", "ignore"))
    return "".join(pem)


def ssl_context(refresh: bool = False) -> ssl.SSLContext:
    """One verifying TLS context for every request.

    Python's default store works on Windows (it reads the system store) and on
    most Linux distributions. Some macOS builds ship an incomplete CA file, so
    certificates the OS trusts fail to verify. After such a failure the context
    is rebuilt with the macOS keychain roots added. Verification is never turned
    off. SSL_CERT_FILE still overrides everything, as in OpenSSL."""
    global _ssl_context
    with _ssl_lock:
        if _ssl_context is None or refresh:
            ctx = ssl.create_default_context()
            if refresh and sys.platform == "darwin" and not os.environ.get("SSL_CERT_FILE"):
                roots = _macos_roots()
                if roots:
                    ctx.load_verify_locations(cadata=roots)
            _ssl_context = ctx
        return _ssl_context


def _is_cert_failure(exc: BaseException) -> bool:
    reason = getattr(exc, "reason", exc)
    return isinstance(reason, ssl.SSLCertVerificationError)


def configure(cache: bool = True) -> None:
    global _cache_enabled
    _cache_enabled = cache
    if cache:
        _CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _throttle(host: str) -> None:
    gap = _RATE.get(host, _DEFAULT_RATE)
    with _rate_lock:
        lock = _host_locks.setdefault(host, threading.Lock())
    with lock:
        wait = gap - (time.monotonic() - _last_hit.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        _last_hit[host] = time.monotonic()


def _save_cache(path: Path, raw: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as draft:
        tmp = Path(draft.name)
    try:
        tmp.write_text(raw, encoding="utf-8")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def _cache_path(key: str) -> Path:
    return _CACHE_DIR / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".json")


def get_json(
    url: str,
    params: dict | None = None,
    *,
    retries: int = 3,
    timeout: int = 45,
    headers: dict | None = None,
) -> dict | list:
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(
            {k: v for k, v in params.items() if v is not None}
        )
    return _fetch(url, None, retries=retries, timeout=timeout, headers=headers)


def get_text(
    url: str,
    params: dict | None = None,
    *,
    retries: int = 3,
    timeout: int = 45,
) -> str:
    """Like get_json, for endpoints that answer in XML or plain text."""
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(
            {k: v for k, v in params.items() if v is not None}
        )
    return _fetch(url, None, retries=retries, timeout=timeout, headers={"Accept": "*/*"},
                  as_text=True)


def post_json(
    url: str,
    payload: dict,
    *,
    retries: int = 3,
    timeout: int = 45,
    headers: dict | None = None,
) -> dict | list:
    return _fetch(
        url, json.dumps(payload).encode(), retries=retries, timeout=timeout, headers=headers
    )


def _fetch(
    url: str,
    body: bytes | None,
    *,
    retries: int,
    timeout: int,
    headers: dict | None,
    as_text: bool = False,
) -> dict | list | str:
    cache_key = url + (body.decode("utf-8", "replace") if body else "")
    cp = _cache_path(cache_key)
    if _cache_enabled and cp.is_file():
        try:
            cached = cp.read_text(encoding="utf-8")
            return cached if as_text else json.loads(cached)
        except Exception:
            pass

    host = urllib.parse.urlparse(url).netloc
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if body is not None:
        hdrs["Content-Type"] = "application/json"
    if headers:
        hdrs.update(headers)

    last: Exception | None = None
    for attempt in range(retries):
        _throttle(host)
        try:
            req = urllib.request.Request(
                url, data=body, headers=hdrs, method="POST" if body else "GET"
            )
            with urllib.request.urlopen(req, timeout=timeout, context=ssl_context()) as resp:
                raw = resp.read().decode("utf-8", "replace")
            data = raw if as_text else json.loads(raw)
            if _cache_enabled:
                try:
                    _save_cache(cp, raw)
                except Exception:
                    pass
            return data
        except urllib.error.HTTPError as exc:
            last = exc
            # 4xx other than 429 will not get better by retrying.
            if exc.code not in (429, 500, 502, 503, 504):
                detail = ""
                try:
                    detail = exc.read().decode("utf-8", "replace")[:200]
                except Exception:
                    pass
                raise HttpError(f"HTTP {exc.code} for {url} {detail}") from exc
            if attempt + 1 < retries:
                time.sleep(1.2 * (2**attempt))
        except json.JSONDecodeError as exc:
            raise HttpError(f"non-JSON response from {url}") from exc
        except Exception as exc:  # timeouts, DNS, resets
            last = exc
            if _is_cert_failure(exc) and sys.platform == "darwin" and attempt == 0:
                ssl_context(refresh=True)
                continue
            if attempt + 1 < retries:
                time.sleep(1.0 * (2**attempt))

    raise HttpError(f"{url} failed after {retries} attempts: {last}")


def trunc(text: object, n: int = 400) -> str:
    """Keep tool results small. Context is the scarcest resource in the loop."""
    s = " ".join(str(text or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"
