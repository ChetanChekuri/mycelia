"""Shared HTTP for the data tools. Stdlib only.

Public biomedical APIs are rate-limited and occasionally flaky (Europe PMC
returns a 503 roughly whenever it feels like it). Everything goes through here
so that caching, retry, backoff and polite rate limiting happen once.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import re
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

USER_AGENT = "mycelia/0.1 (research harness; contact: set MYCELIA_CONTACT)"

_CACHE_DIR = Path(".cache/http")
_cache_enabled = True

# Limits for untrusted network responses and retry hints.
MAX_RESPONSE_BYTES = 10 * 1024 * 1024
MAX_ERROR_BODY = 1024
MAX_RETRY_AFTER = 60.0
CACHE_TTL_SECONDS = 24 * 60 * 60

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


def _validate_url(url: str) -> urllib.parse.SplitResult:
    """Only plain http/https URLs, without userinfo or control characters."""
    if not isinstance(url, str) or not url.strip():
        raise HttpError("invalid URL")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in url):
        raise HttpError("invalid URL: control characters are not allowed")
    try:
        parsed = urllib.parse.urlsplit(url)
        scheme = parsed.scheme.lower()
        if scheme not in ("http", "https"):
            raise HttpError(f"unsupported URL scheme {parsed.scheme!r}: only http and https are allowed")
        if "@" in parsed.netloc or parsed.username is not None or parsed.password is not None:
            raise HttpError("invalid URL: userinfo is not allowed")
        if not parsed.hostname:
            raise HttpError("invalid URL: missing host")
        _ = parsed.port  # raises ValueError for a malformed port
    except HttpError:
        raise
    except ValueError:
        raise HttpError("invalid URL") from None
    return parsed


def _safe_url(url: str) -> str:
    """A URL safe for error messages: host and path only, no query/fragment/userinfo."""
    try:
        p = urllib.parse.urlsplit(url)
        host = p.netloc.rsplit("@", 1)[-1]
        if p.scheme and host:
            return f"{p.scheme}://{host}{p.path}"
        return p.path or "[invalid URL]"
    except Exception:  # noqa: BLE001
        return "[invalid URL]"


_SECRET_PARAM = re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|token|secret|password|key)=([^&\s\"']+)")
_BEARER = re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._~+/=-]+")


def _clean_text(text: object, limit: int = 200) -> str:
    s = "".join(" " if (ord(ch) < 32 or ord(ch) == 127) else ch for ch in str(text or ""))
    s = " ".join(s.split())
    return s if len(s) <= limit else s[: limit - 1] + "…"


def _redact(text: object, url: str = "") -> str:
    s = _clean_text(text, 2000)
    safe = _safe_url(url) if url else ""
    if url:
        s = s.replace(url, safe)
        try:
            p = urllib.parse.urlsplit(url)
            for _, value in urllib.parse.parse_qsl(p.query, keep_blank_values=True):
                if len(value) >= 3:
                    s = s.replace(value, "[redacted]")
            if p.query and len(p.query) > 3:
                s = s.replace(p.query, "[redacted]")
            if p.fragment and len(p.fragment) > 3:
                s = s.replace(p.fragment, "[redacted]")
        except Exception:  # noqa: BLE001
            pass
    s = _SECRET_PARAM.sub(r"\1=[redacted]", s)
    s = _BEARER.sub(r"\1 [redacted]", s)
    return s


def _clean_detail(text: object, url: str = "") -> str:
    return _redact(text, url)[:200]


def _retry_after(headers) -> float | None:
    """Seconds to wait from a Retry-After header (integer seconds or HTTP-date), capped."""
    if headers is None:
        return None
    try:
        value = headers.get("Retry-After")
    except Exception:  # noqa: BLE001
        return None
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    secs: float | None = None
    try:
        secs = float(text)
    except ValueError:
        try:
            dt = parsedate_to_datetime(text)
            if dt is None:
                return None
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            secs = dt.timestamp() - time.time()
        except (TypeError, ValueError, OverflowError):
            return None
    if secs is None or secs != secs or secs in (float("inf"), float("-inf")):
        return None
    return max(0.0, min(float(secs), MAX_RETRY_AFTER))


_REAL_URLOPEN = urllib.request.urlopen


def _origin(url: str) -> tuple:
    p = urllib.parse.urlsplit(url)
    scheme = p.scheme.lower()
    return scheme, p.hostname, p.port or {"http": 80, "https": 443}.get(scheme)


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuses redirects to non-http(s) schemes, userinfo, or https downgrades.

    urllib copies every request header to the redirect target. A credential is
    meant for one server only, so on a change of origin nothing but the plain
    descriptive headers goes along."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        current = getattr(req, "full_url", "") or ""
        try:
            target = urllib.parse.urljoin(current, newurl)
            _validate_url(target)
            old_scheme = urllib.parse.urlsplit(current).scheme.lower()
            new_scheme = urllib.parse.urlsplit(target).scheme.lower()
            if old_scheme == "https" and new_scheme != "https":
                raise HttpError("refusing redirect from https to an insecure URL")
        except HttpError as exc:
            raise HttpError(f"unsafe redirect from {_safe_url(current)}: {exc}") from None
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and _origin(new.full_url) != _origin(current):
            new.headers = {k: v for k, v in new.headers.items() if k.lower() in ("user-agent", "accept")}
        return new


def _open(req: urllib.request.Request, timeout: int):
    """Open a request with redirect validation, while honouring a patched urlopen."""
    if urllib.request.urlopen is not _REAL_URLOPEN:
        # Tests and offline guards patch urllib.request.urlopen; keep that path.
        return urllib.request.urlopen(req, timeout=timeout, context=ssl_context())
    opener = urllib.request.build_opener(
        _SafeRedirectHandler(), urllib.request.HTTPSHandler(context=ssl_context()))
    return opener.open(req, timeout=timeout)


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
        try:
            _CACHE_DIR.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass        # read-only folder: requests still work, uncached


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


def _cache_read(path: Path):
    if not path.is_file():
        return False, None
    try:
        if CACHE_TTL_SECONDS is not None and time.time() - path.stat().st_mtime > CACHE_TTL_SECONDS:
            return False, None
        return True, path.read_text(encoding="utf-8")
    except OSError:
        return False, None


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
    _validate_url(url)
    method = "POST" if body is not None else "GET"
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if body is not None:
        hdrs["Content-Type"] = "application/json"
    if headers:
        hdrs.update(headers)

    # The one POST user is Open Targets' read-only GraphQL search, so the body
    # is part of the key and POST answers are cached like GET ones.
    cacheable = bool(_cache_enabled)
    cache_key = json.dumps(
        [method, url, bool(as_text), sorted((str(k), str(v)) for k, v in hdrs.items()),
         hashlib.sha256(body or b"").hexdigest()],
        separators=(",", ":"), ensure_ascii=False,
    )
    cp = _cache_path(cache_key)
    if cacheable:
        hit, cached = _cache_read(cp)
        if hit and cached is not None:
            try:
                return cached if as_text else json.loads(cached)
            except Exception:  # noqa: BLE001 - corrupt cache entry: fetch fresh
                pass

    parsed = _validate_url(url)
    host = parsed.netloc
    retries = max(1, int(retries or 1))
    last: Exception | None = None
    attempt = 0
    cert_refreshed = False
    while attempt < retries:
        _throttle(host)
        try:
            req = urllib.request.Request(
                url, data=body, headers=hdrs, method=method
            )
            with _open(req, timeout) as resp:
                final_url = resp.geturl() if callable(getattr(resp, "geturl", None)) else None
                if isinstance(final_url, str) and final_url:
                    _validate_url(final_url)
                    if parsed.scheme.lower() == "https" and \
                            urllib.parse.urlsplit(final_url).scheme.lower() != "https":
                        raise HttpError(f"refusing insecure redirect for {_safe_url(url)}")
                reader = getattr(resp, "read", None)
                if not callable(reader):
                    raise HttpError(f"invalid HTTP response from {_safe_url(url)}")
                try:
                    raw_bytes = reader(MAX_RESPONSE_BYTES + 1)
                except TypeError:
                    raw_bytes = reader()
                if isinstance(raw_bytes, str):
                    raw_text = raw_bytes
                    if len(raw_text.encode("utf-8", "replace")) > MAX_RESPONSE_BYTES:
                        raise HttpError(
                            f"response from {_safe_url(url)} is too large "
                            f"(limit {MAX_RESPONSE_BYTES} bytes)")
                else:
                    raw_bytes = (bytes(raw_bytes) if isinstance(raw_bytes, (bytes, bytearray))
                                 else bytes(raw_bytes or b""))
                    if len(raw_bytes) > MAX_RESPONSE_BYTES:
                        raise HttpError(
                            f"response from {_safe_url(url)} is too large "
                            f"(limit {MAX_RESPONSE_BYTES} bytes)")
                    # read(n) returns a cut-off body without an error, unlike
                    # read(). Raise so that it is retried and never cached.
                    left = getattr(resp, "length", None)
                    if isinstance(left, int) and left > 0:
                        raise http.client.IncompleteRead(raw_bytes, left)
                    raw_text = raw_bytes.decode("utf-8", "replace")
            if as_text:
                data: dict | list | str = raw_text
            else:
                try:
                    data = json.loads(raw_text)
                except (json.JSONDecodeError, ValueError):
                    raise HttpError(f"non-JSON response from {_safe_url(url)}") from None
            # GraphQL reports a failure as 200 with "errors": do not keep it.
            if cacheable and not (body is not None and isinstance(data, dict) and data.get("errors")):
                try:
                    _save_cache(cp, raw_text)
                except Exception:  # noqa: BLE001
                    pass
            return data
        except HttpError:
            raise
        except urllib.error.HTTPError as exc:
            last = exc
            # 4xx other than 429 will not get better by retrying.
            if exc.code not in (429, 500, 502, 503, 504):
                detail = ""
                try:
                    raw = exc.read(MAX_ERROR_BODY)
                    detail = raw.decode("utf-8", "replace") if isinstance(raw, (bytes, bytearray)) else str(raw or "")
                except Exception:  # noqa: BLE001
                    pass
                finally:
                    try:
                        exc.close()
                    except Exception:  # noqa: BLE001
                        pass
                detail = _clean_detail(detail, url)
                msg = f"HTTP {exc.code} for {_safe_url(url)}"
                if detail:
                    msg += f" {detail}"
                raise HttpError(msg) from exc
            try:
                exc.close()
            except Exception:  # noqa: BLE001
                pass
            if attempt + 1 < retries:
                delay = _retry_after(getattr(exc, "headers", None))
                if delay is None:
                    delay = 1.2 * (2 ** attempt)
                time.sleep(delay)
                attempt += 1
                continue
            break
        except json.JSONDecodeError:
            raise HttpError(f"non-JSON response from {_safe_url(url)}") from None
        except Exception as exc:  # timeouts, DNS, resets
            last = exc
            if _is_cert_failure(exc) and sys.platform == "darwin" and not cert_refreshed:
                cert_refreshed = True
                ssl_context(refresh=True)
                continue        # certificate refresh does not consume an attempt
            if attempt + 1 < retries:
                time.sleep(1.0 * (2 ** attempt))
                attempt += 1
                continue
            break

    detail = _clean_detail(last if last is not None else "unknown error", url)
    raise HttpError(f"{_safe_url(url)} failed after {retries} attempts: {detail}")


def trunc(text: object, n: int = 400) -> str:
    """Keep tool results small. Context is the scarcest resource in the loop."""
    s = " ".join(str(text or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"
