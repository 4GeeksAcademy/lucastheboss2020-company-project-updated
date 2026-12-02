"""Server-written task ownership, expiring with the Celery result backend."""
import hashlib

from fastapi import HTTPException
from .rate_limit import get_redis
from . import audit

RESULT_TTL = 86400


def _key(task_id):
    return "trackflow:task-owner:" + task_id


def _owner(user):
    identity = user.get("user_uuid") or user.get("id")
    if not identity:
        raise HTTPException(403, "A verified TrackFlow account is required.")
    return hashlib.sha256(str(identity).encode()).hexdigest()


def register_task(task_id, user):
    try:
        if not get_redis().set(_key(task_id), _owner(user), ex=RESULT_TTL, nx=True):
            raise RuntimeError("Task identity already registered")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(503, "Task authorization is temporarily unavailable.") from None


def require_task_owner(task_id, user):
    owner = _owner(user)
    try:
        expected = get_redis().get(_key(task_id))
        if isinstance(expected, bytes):
            expected = expected.decode("ascii")
    except Exception:
        raise HTTPException(503, "Task authorization is temporarily unavailable.") from None
    if expected != owner:
        audit.record("reporting", "blocked", "task_access_denied")
        # Neither existence nor task state is disclosed across accounts.
        raise HTTPException(404, "Task not found or has expired.")
