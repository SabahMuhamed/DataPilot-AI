
import copy
import hashlib
import json
import os
import threading
import time
from collections import OrderedDict


CACHE_TTL_SECONDS = int(
    os.getenv("ANALYTICS_CACHE_TTL_SECONDS", "60")
)

CACHE_MAX_ENTRIES = int(
    os.getenv("ANALYTICS_CACHE_MAX_ENTRIES", "256")
)

_cache = OrderedDict()
_cache_lock = threading.Lock()


def _make_cache_key(tool_name: str, params: dict, db) -> str:
    """
    Create a stable key from the database, tool name and parameters.
    The final key is hashed so database connection details are not
    stored as readable cache keys.
    """

    database_url = str(db.get_bind().url)

    payload = {
        "database": database_url,
        "tool": tool_name,
        "params": params,
    }

    serialized = json.dumps(
        payload,
        sort_keys=True,
        default=str,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def get_cached_result(key: str):
    """
    Return a copy of a valid cached result.
    Return None if the key is missing or expired.
    """

    now = time.monotonic()

    with _cache_lock:
        entry = _cache.get(key)

        if entry is None:
            return None

        expires_at, result = entry

        if now >= expires_at:
            del _cache[key]
            return None

        # Mark this entry as recently used.
        _cache.move_to_end(key)

        return copy.deepcopy(result)


def set_cached_result(key: str, result):
    """
    Store a copy of the result with a TTL.
    Evict the least recently used entry when full.
    """

    if CACHE_TTL_SECONDS <= 0 or CACHE_MAX_ENTRIES <= 0:
        return

    expires_at = time.monotonic() + CACHE_TTL_SECONDS

    with _cache_lock:
        _cache[key] = (
            expires_at,
            copy.deepcopy(result),
        )

        _cache.move_to_end(key)

        while len(_cache) > CACHE_MAX_ENTRIES:
            _cache.popitem(last=False)


def clear_analytics_cache():
    """Clear all cached analytics results."""

    with _cache_lock:
        _cache.clear()


def get_analytics_cache_stats():
    """Return basic cache statistics."""

    now = time.monotonic()

    with _cache_lock:
        expired_keys = [
            key
            for key, (expires_at, _) in _cache.items()
            if now >= expires_at
        ]

        for key in expired_keys:
            del _cache[key]

        return {
            "entries": len(_cache),
            "max_entries": CACHE_MAX_ENTRIES,
            "ttl_seconds": CACHE_TTL_SECONDS,
        }
