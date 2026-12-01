"""Controlled cross-account task access; never touches real customer records."""
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException
from services import task_api
from services.security import task_access


@pytest.fixture(autouse=True)
def task_store(monkeypatch):
    values = {}
    store = SimpleNamespace(
        get=lambda key: values.get(key),
        set=lambda key, value, **kwargs: values.setdefault(key, value),
    )
    monkeypatch.setattr(task_access, "get_redis", lambda: store)
    return store


def test_foreign_task_is_denied_before_result_lookup(monkeypatch):
    monkeypatch.setattr(task_api.celery_app, "AsyncResult", lambda _: pytest.fail("Foreign result was accessed"))
    with pytest.raises(HTTPException) as error:
        task_api.get_task_status(str(uuid4()), {"id": "other-account"})
    assert error.value.status_code == 404


def test_owner_can_poll_and_other_account_cannot(monkeypatch):
    task_id = str(uuid4())
    task_access.register_task(task_id, {"id": "owner"})
    monkeypatch.setattr(task_api.celery_app, "AsyncResult", lambda _: SimpleNamespace(state="SUCCESS", result={"week_start": "2026-11-23"}))
    assert task_api.get_task_status(task_id, {"id": "owner"}).status == "SUCCESS"
    with pytest.raises(HTTPException) as error:
        task_api.get_task_status(task_id, {"id": "other-account"})
    assert error.value.status_code == 404


def test_store_failure_fails_closed(task_store):
    task_store.get = lambda _: (_ for _ in ()).throw(ConnectionError())
    with pytest.raises(HTTPException) as error:
        task_access.require_task_owner(str(uuid4()), {"id": "owner"})
    assert error.value.status_code == 503


def test_failure_does_not_disclose_exception(monkeypatch):
    task_id = str(uuid4())
    task_access.register_task(task_id, {"id": "owner"})
    monkeypatch.setattr(task_api.celery_app, "AsyncResult", lambda _: SimpleNamespace(state="FAILURE", result=RuntimeError("private-connection-string")))
    monkeypatch.setattr(task_api, "read_dlq", lambda _: None)
    assert "private-connection" not in task_api.get_task_status(task_id, {"id": "owner"}).error
