import asyncio
from datetime import timedelta
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect
from sqlmodel import create_engine, Session, select
from services.realtime.chat_store import ChatStore, ChatSession, ChatMessage, create_tables
from services.realtime.chat_runtime import ChatRuntime
from services.realtime import chat as api
from backend.auth import get_current_user
from services.rfp_intake.models import now


@pytest.fixture
def chats(tmp_path):
    engine = create_engine("sqlite:///" + str(tmp_path / "chat.db"), connect_args={"check_same_thread": False})
    create_tables(engine)
    yield ChatStore(engine)
    engine.dispose()


def test_owner_history_and_crash_recovery(chats):
    identifier = chats.create("alice")["session_id"]
    assert chats.snapshot(identifier, "bob") is None
    generation, reply, _ = chats.begin(identifier, "alice", "Tracking question")
    assert chats.begin(identifier, "alice", "Duplicate") is None
    assert chats.save(identifier, generation, reply, "Partial", 1)
    assert chats.snapshot(identifier, "alice")["messages"][-1]["text"] == "Partial"
    with Session(chats.engine) as db:
        row = db.get(ChatSession, identifier); row.lease_until = now() - timedelta(seconds=1)
        db.add(row); db.commit()
    restored = chats.snapshot(identifier, "alice")
    assert restored["generation_id"] is None
    assert restored["messages"][-1]["status"] == "interrupted"
    assert not chats.save(identifier, generation, reply, "Stale token", 2)


def test_cancel_redirect_fanout_and_rehydrate(chats):
    async def scenario():
        called, cancelled = [], asyncio.Event()
        async def producer(question, emit):
            called.append(question)
            try:
                await emit("Partial: " + question)
                if question == "tracking":
                    await asyncio.Event().wait()
                return {"answer": "Partial: " + question}
            finally:
                # Cancellation may arrive inside emit's persistence await, not
                # only after it returns. Both must unwind the producer.
                if question == "tracking": cancelled.set()
        runtime = ChatRuntime(chats, producer)
        identifier = chats.create("alice")["session_id"]
        room = runtime.room(identifier)
        first, second = asyncio.Queue(256), asyncio.Queue(256)
        room.subscribers.update({first, second})
        await runtime.command(identifier, "alice", "user_message", "tracking")
        while not any(m["text"] for m in chats.snapshot(identifier, "alice")["messages"] if m["role"] == "assistant"):
            await asyncio.sleep(.01)
        await runtime.command(identifier, "alice", "interrupt_requested", "returns")
        await room.task
        assert cancelled.is_set() and called == ["tracking", "returns"]
        a = [first.get_nowait() for _ in range(first.qsize())]
        b = [second.get_nowait() for _ in range(second.qsize())]
        assert a == b
        names = [e["event"] for e in a]
        assert names.count("generation_interrupted") == 1 and names.count("generation_completed") == 1
        cut = names.index("generation_interrupted")
        old = a[cut]["data"]["generation_id"]
        assert all(e["data"].get("generation_id") != old for e in a[cut+1:])
        snapshot = chats.snapshot(identifier, "alice")
        assert [m["status"] for m in snapshot["messages"] if m["role"] == "assistant"] == ["interrupted", "completed"]
        assert snapshot["thread_id"] == identifier
    asyncio.run(scenario())


def test_slow_subscriber_must_rehydrate(chats):
    runtime = ChatRuntime(chats)
    room = runtime.room("fixture")
    queue = asyncio.Queue(1); room.subscribers.add(queue)
    runtime.publish("fixture", "token_chunk", {"token": "a"})
    runtime.publish("fixture", "token_chunk", {"token": "b"})
    assert queue.get_nowait()["event"] == "resync_required"
    assert queue not in room.subscribers


@pytest.fixture
def client(chats, monkeypatch):
    service = ChatRuntime(chats)
    monkeypatch.setattr(api, "runtime", lambda: service)
    def verify(token):
        if token not in {"alice", "bob"}: raise HTTPException(401, "Invalid token")
        return {"user_uuid": token, "is_active": True}
    monkeypatch.setattr(api, "get_current_user", verify)
    app = FastAPI(); app.include_router(api.router)
    yield TestClient(app), app


def test_http_and_websocket_auth_ownership_validation(client, chats):
    c, app = client
    assert c.post("/agent/chats").status_code == 401
    app.dependency_overrides[get_current_user] = lambda: {"user_uuid": "alice"}
    created = c.post("/agent/chats").json()
    identifier = created["session_id"]
    assert created["agent_id"] == "first_line_cx"
    path = "/agent/chats/" + identifier + "/ws"
    with pytest.raises(WebSocketDisconnect):
        with c.websocket_connect(path, headers={"origin": "https://evil.example"}): pass
    for token, code in [("invalid", 4401), ("bob", 4404)]:
        with c.websocket_connect(path, headers={"origin": "http://localhost:3000"}) as socket:
            socket.send_json({"event": "authenticate", "data": {"token": token}})
            with pytest.raises(WebSocketDisconnect) as error: socket.receive_json()
            assert error.value.code == code
    with c.websocket_connect(path, headers={"origin": "http://localhost:3000"}) as socket:
        socket.send_json({"event": "authenticate", "data": {"token": "alice"}})
        snapshot = socket.receive_json()
        assert snapshot["event"] == "session_snapshot" and snapshot["data"]["session_id"] == identifier
        socket.send_json({"event": "user_message", "data": {"session_id": "wrong", "text": "hi"}})
        assert socket.receive_json()["data"]["code"] == "validation_error"
    app.dependency_overrides[get_current_user] = lambda: {"user_uuid": "bob"}
    assert c.get("/agent/chats/" + identifier).status_code == 404


def test_streaming_gate_emits_before_provider_finishes_and_closes_on_cancel():
    from types import SimpleNamespace
    from data.process.rag import RetrievedChunk
    from services.agent_harness.policy import AgentHarness
    from services.agent_harness.streaming import query_guarded_stream
    chunks = [RetrievedChunk(score=.9, payload={"source_document": "company", "section": "Services", "country": "shared", "text": "TrackFlow provides warehouse logistics."})]
    async def scenario():
        gate, closed, received = asyncio.Event(), asyncio.Event(), []
        class Model:
            async def astream(self, prompts):
                try:
                    yield SimpleNamespace(content="TrackFlow provides warehouse logistics. ")
                    yield SimpleNamespace(content="[company | Services]")
                    await gate.wait()
                    yield SimpleNamespace(content=" More text.")
                finally: closed.set()
        harness = AgentHarness()
        ctx = harness.inspect_input("What warehouse logistics does TrackFlow provide?")
        async def emit(token): received.append(token)
        task = asyncio.create_task(query_guarded_stream(ctx.question, harness, ctx, Model(), emit, retriever=lambda _: chunks))
        for _ in range(100):
            if received: break
            await asyncio.sleep(.01)
        assert received and not task.done()  # genuine live provider output
        task.cancel()
        with pytest.raises(asyncio.CancelledError): await task
        assert closed.is_set()
    asyncio.run(scenario())


def test_unsafe_provider_suffix_is_never_published():
    from types import SimpleNamespace
    from data.process.rag import RetrievedChunk
    from services.agent_harness.policy import AgentHarness, SAFE_FALLBACK
    from services.agent_harness.streaming import query_guarded_stream
    chunks = [RetrievedChunk(score=.9, payload={"source_document": "company", "section": "Services", "country": "shared", "text": "TrackFlow provides warehouse logistics."})]
    async def scenario():
        emitted = []
        synthetic_secret = "sk-" + "synthetic-" * 4
        class Model:
            async def astream(self, prompts):
                yield SimpleNamespace(content="TrackFlow provides warehouse logistics. [company | Services]")
                yield SimpleNamespace(content=" A private api_key is " + synthetic_secret + ".")
        harness = AgentHarness()
        ctx = harness.inspect_input("What warehouse logistics does TrackFlow provide?")
        async def emit(token): emitted.append(token)
        answer = await query_guarded_stream(ctx.question, harness, ctx, Model(), emit, retriever=lambda _: chunks)
        assert emitted and synthetic_secret not in "".join(emitted)
        assert answer == SAFE_FALLBACK
    asyncio.run(scenario())
