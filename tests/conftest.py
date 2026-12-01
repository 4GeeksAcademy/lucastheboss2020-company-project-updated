"""Tests explicitly replace the Redis boundary; production has no bypass switch.

The real Lua/Redis concurrency test constructs its own Redis client and therefore
does not use this fixture. CI supplies its existing disposable Redis service.
"""
import pytest
from services.security import rate_limit
from tests.security.support import QuotaRedisFixture


@pytest.fixture(autouse=True)
def isolated_model_quota(monkeypatch):
    backend = QuotaRedisFixture()
    monkeypatch.setattr(rate_limit, "get_redis", lambda: backend)
    return backend
