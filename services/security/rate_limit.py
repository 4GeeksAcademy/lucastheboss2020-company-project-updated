"""Atomic shared Redis quotas, enforced before any model call or job dispatch."""
import hashlib
import os
from functools import lru_cache
from uuid import uuid4

import redis
from fastapi import Depends, HTTPException, Request
from backend.auth import get_current_user
from . import audit

# Redis owns the clock, increment and expiry: API workers cannot race or reset a quota.
SCRIPT = """
local now = tonumber(redis.call('TIME')[1])
local window = tonumber(ARGV[2])
local key = KEYS[1] .. ':' .. math.floor(now / window)
local count = tonumber(redis.call('GET', key) or '0')
local retry = window - (now % window)
if count >= tonumber(ARGV[1]) then return {0, retry} end
count = redis.call('INCR', key)
if count == 1 then redis.call('EXPIRE', key, retry + 1) end
return {1, retry}
"""
POLICIES = {"ai": (30, 60), "rfp": (30, 600)}


@lru_cache(maxsize=1)
def get_redis():
    url = os.environ.get("REDIS_URL", "").strip()
    if not url.startswith(("redis://", "rediss://")):
        raise ValueError("Redis configuration is required")
    return redis.Redis.from_url(url, socket_connect_timeout=2, socket_timeout=2)


def check_budget(subject, bucket):
    limit, window = POLICIES[bucket]
    # No bearer token, email or raw user identifier appears in Redis keys or logs.
    identity = hashlib.sha256(("trackflow:quota:" + subject).encode()).hexdigest()
    try:
        result = get_redis().eval(SCRIPT, 1, "trackflow:ai-budget:" + bucket + ":" + identity, limit, window)
        if not isinstance(result, (list, tuple)) or len(result) != 2 or int(result[0]) not in {0, 1}:
            raise ValueError("Invalid budget result")
        permitted, retry = map(int, result)
        if not 1 <= retry <= window:
            raise ValueError("Invalid budget reset")
    except Exception:
        audit.record("rfp" if bucket == "rfp" else "agent", "blocked", "quota_unavailable")
        raise HTTPException(503, "AI request protection is temporarily unavailable. Please retry.",
                            headers={"Retry-After": "5"}) from None
    if not permitted:
        audit.record("rfp" if bucket == "rfp" else "agent", "blocked", "quota")
        raise HTTPException(429, "AI request limit reached. Please wait before trying again.",
                            headers={"Retry-After": str(retry)})


async def require_model_budget(request: Request, user: dict = Depends(get_current_user)):
    """Authentication is unchanged; caller identity comes only from its verified dependency."""
    subject = user.get("user_uuid") or user.get("id")
    if not subject:
        raise HTTPException(403, "A verified TrackFlow account is required.")
    path = request.url.path
    operation = "rfp" if path.startswith("/rfp/") else "knowledge" if path.startswith("/knowledge/") else "agent"
    token = audit.request_id.set(str(uuid4()))
    try:
        check_budget(str(subject), "rfp" if operation == "rfp" else "ai")
        audit.record(operation, "allowed", "authenticated")
        try:
            yield
        except Exception:
            audit.record(operation, "failed", "request_failed")
            raise
        else:
            audit.record(operation, "completed", "request_finished")
    finally:
        audit.request_id.reset(token)
