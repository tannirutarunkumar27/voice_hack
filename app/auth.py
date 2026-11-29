"""
Optional shared-PIN login. OFF unless MAALCHECK_PIN is set, so the project still
starts with no configuration and no keys.

Set MAALCHECK_PIN on any deployment that is reachable from the internet. With it
set, every /api route except health, login and session needs the session cookie.

What this is, honestly: one shared secret for one site. It stops strangers; it
does not identify people. The "actor" name written to the audit log is still
typed by the user and is advisory. A real per-user login is out of scope here.

The cookie value is derived from the PIN, so it stays valid across restarts and
stops working the moment the PIN changes. Wrong guesses are rate limited per
client address (behind a single proxy that address is shared, which locks
everyone out for a minute rather than letting an attacker rotate addresses).
"""

from __future__ import annotations

import hashlib
import hmac
import os
import time
from collections import defaultdict, deque

COOKIE = "mc_session"
MAX_FAILS = 5
WINDOW_SECONDS = 60
SESSION_SECONDS = 12 * 3600

PUBLIC_PATHS = {"/api/health", "/api/login", "/api/logout", "/api/session"}   # /health and /healthz are not under /api, so never gated
PUBLIC_PREFIXES = ("/api/verify/",)       # the other side checks a code without our PIN

_fails: dict[str, deque] = defaultdict(deque)


def pin() -> str:
    return os.environ.get("MAALCHECK_PIN", "").strip()


def required() -> bool:
    return bool(pin())


def token() -> str:
    key = hashlib.sha256(("maalcheck:" + pin()).encode("utf-8")).digest()
    return hmac.new(key, b"session-v1", hashlib.sha256).hexdigest()


def valid(cookie: str | None) -> bool:
    return bool(cookie) and required() and hmac.compare_digest(cookie, token())


def check_pin(candidate: str) -> bool:
    return required() and hmac.compare_digest(candidate.encode("utf-8"), pin().encode("utf-8"))


def _prune(who: str) -> deque:
    q = _fails[who]
    cutoff = time.monotonic() - WINDOW_SECONDS
    while q and q[0] < cutoff:
        q.popleft()
    return q


def locked(who: str) -> bool:
    return len(_prune(who)) >= MAX_FAILS


def record_failure(who: str) -> None:
    _prune(who).append(time.monotonic())


def clear(who: str) -> None:
    _fails.pop(who, None)
