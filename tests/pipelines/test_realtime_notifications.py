import asyncio
import json
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import Session, select
from tests.pipelines.test_rfp_intake import store, ticket, ModelFixture, FORMAL, INVALID
from data.pipelines.rfp_intake.runner import process_ticket
from services.realtime.events import RfpArrival, record_arrival, arrivals, latest
from services.realtime import notifications as api
from backend.auth import get_current_user


def test_verified_arrival_is_durable_once_even_when_retried(store, tmp_path):
    t = ticket(store, tmp_path)
    process_ticket(store, t.ticket_id, ModelFixture(), lambda _: FORMAL)
    events = arrivals(store.engine, "alice", 0)
    assert len(events) == 1
    identifier, payload = events[0]
    assert payload["ticket_id"] == t.ticket_id and payload["status"] == "analyzing"
    assert "data" not in payload and "raw_pdf_path" not in payload
    assert arrivals(store.engine, "bob", 0) == []
    assert arrivals(store.engine, "alice", identifier) == []
    assert not record_arrival(store.engine, t.ticket_id, "stale")
    assert latest(store.engine, "alice") == identifier


def test_rejected_document_never_announced(store, tmp_path):
    t = ticket(store, tmp_path)
    process_ticket(store, t.ticket_id, ModelFixture(INVALID), lambda _: INVALID)
    assert arrivals(store.engine, "alice", 0) == []


def test_classifier_acceptance_notifies_before_extraction(store, tmp_path):
    t = ticket(store, tmp_path)
    def fail_extraction(schema, value, payload):
        if schema.__name__ == "Plan":
            assert len(arrivals(store.engine, "alice", 0)) == 1
            raise RuntimeError("fixture extraction failure")
        return value
    try:
        process_ticket(store, t.ticket_id, ModelFixture(mutate=fail_extraction), lambda _: FORMAL)
    except RuntimeError:
        pass
    assert len(arrivals(store.engine, "alice", 0)) == 1
    store.prepare_retry(t.ticket_id, "alice")
    process_ticket(store, t.ticket_id, ModelFixture(), lambda _: FORMAL)
    assert len(arrivals(store.engine, "alice", 0)) == 1


def test_sse_auth_and_cursor_validation(store):
    app = FastAPI()
    app.include_router(api.router)
    app.dependency_overrides[api.get_engine] = lambda: store.engine
    with TestClient(app) as c:
        assert c.get("/rfp/events").status_code == 401
        app.dependency_overrides[get_current_user] = lambda: {"user_uuid": "alice"}
        assert c.get("/rfp/events?after=-1").status_code == 422
        assert c.get("/rfp/events?after=999").status_code == 409


def test_actual_sse_wire_replay_and_fanout(store, tmp_path):
    from sqlmodel import create_engine
    from services.rfp_intake.models import create_tables
    from services.rfp_intake.store import Store
    # StaticPool's one SQLite connection cannot serve 50 concurrent readers.
    # Use a real connection pool against the same durable database file.
    engine = create_engine("sqlite:///" + str(tmp_path / "fanout.db"), connect_args={"check_same_thread": False})
    create_tables(engine)
    store = Store(engine)
    t = ticket(store, tmp_path)
    process_ticket(store, t.ticket_id, ModelFixture(), lambda _: FORMAL)
    app = FastAPI()
    app.include_router(api.router)
    app.dependency_overrides[api.get_engine] = lambda: store.engine
    app.dependency_overrides[get_current_user] = lambda: {"user_uuid": "alice"}
    async def connection():
        sent, done = [], asyncio.Event()
        async def receive():
            await done.wait()
            return {"type": "http.disconnect"}
        async def send(message):
            sent.append(message)
            if message.get("type") == "http.response.body" and b"rfp_ticket_created" in message.get("body", b""):
                done.set()
        scope = {"type": "http", "asgi": {"version": "3.0"}, "method": "GET", "scheme": "http",
                 "path": "/rfp/events", "raw_path": b"/rfp/events", "query_string": b"after=0",
                 "headers": [], "server": ("test", 80), "client": ("test", 123)}
        await asyncio.wait_for(app(scope, receive, send), 5)
        headers = dict(sent[0]["headers"])
        assert headers[b"content-type"].startswith(b"text/event-stream")
        assert headers[b"x-accel-buffering"] == b"no"
        body = b"".join(m.get("body", b"") for m in sent).decode()
        event = body.split("event: rfp_ticket_created\n")[1]
        assert json.loads(event.split("data: ")[1].split("\n")[0])["ticket_id"] == t.ticket_id
        assert "id: " in body
    async def fanout():
        await asyncio.gather(*(connection() for _ in range(50)))
    asyncio.run(fanout())
    engine.dispose()
