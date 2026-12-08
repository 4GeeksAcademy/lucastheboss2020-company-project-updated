"""Same-JWT WebSocket transport for the secured first-line CX agent."""
import asyncio
import os
from functools import lru_cache
from urllib.parse import urlparse
from uuid import UUID
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from backend.auth import get_current_user
from services.database import engine
from services.rfp_intake.router import owner
from .chat_store import ChatStore
from .chat_runtime import ChatRuntime

router = APIRouter(tags=["First-line CX chat"])


@lru_cache(maxsize=1)
def runtime():
    return ChatRuntime(ChatStore(engine))


@router.post("/agent/chats", status_code=201)
async def create_chat(user: dict = Depends(get_current_user)):
    return await asyncio.to_thread(runtime().store.create, owner(user))


@router.get("/agent/chats/{session_id}")
async def chat_snapshot(session_id: UUID, user: dict = Depends(get_current_user)):
    snapshot = await asyncio.to_thread(runtime().store.snapshot, str(session_id), owner(user))
    if snapshot is None: raise HTTPException(404, "Chat session not found.")
    return snapshot


class CommandData(BaseModel):
    model_config = ConfigDict(extra="forbid")
    session_id: str
    text: str | None = Field(None, max_length=2000)
    new_input: str | None = Field(None, max_length=2000)


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event: str
    data: CommandData


def origin_allowed(socket):
    origin = socket.headers.get("origin")
    if not origin: return False
    allowed = {v.strip().rstrip("/") for v in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:3001").split(",")}
    # Same-host Next.js rewrite, including the exact current Codespaces hostname.
    forwarded = socket.headers.get("x-forwarded-host")
    host = forwarded or socket.headers.get("host", "")
    parsed = urlparse(origin)
    return origin.rstrip("/") in allowed or (parsed.scheme in {"http", "https"} and parsed.netloc == host)


@router.websocket("/agent/chats/{session_id}/ws")
async def chat_socket(socket: WebSocket, session_id: UUID):
    if not origin_allowed(socket):
        await socket.close(code=4403); return
    await socket.accept()
    try:
        raw = await asyncio.wait_for(socket.receive_text(), 10)
        if len(raw) > 8192: raise ValueError()
        import json
        auth = json.loads(raw)
        if not isinstance(auth, dict) or not isinstance(auth.get("data"), dict) or auth.get("event") != "authenticate" or not isinstance(auth["data"].get("token"), str):
            raise ValueError()
        token = auth["data"]["token"]
        user = await asyncio.to_thread(get_current_user, token)
        actor = owner(user)
    except (HTTPException, ValueError, KeyError, asyncio.TimeoutError, WebSocketDisconnect):
        await socket.close(code=4401); return
    identifier = str(session_id)
    service = runtime()
    if not await asyncio.to_thread(service.store.owned, identifier, actor):
        await socket.close(code=4404); return
    try: room = service.room(identifier)
    except RuntimeError:
        await socket.close(code=4429); return
    queue = asyncio.Queue(maxsize=256)
    # Subscribe before taking snapshot: sequence numbers let clients dedupe any
    # chunks that appear in both the persisted snapshot and queued live delivery.
    room.subscribers.add(queue)

    async def send():
        while True:
            event = await queue.get()
            await asyncio.wait_for(socket.send_json(event), 10)
            if event["event"] == "resync_required":
                await socket.close(code=4410); return

    async def receive():
        while True:
            raw = await socket.receive_text()
            if len(raw) > 12000:
                await socket.close(code=4400); return
            try:
                command = Command.model_validate_json(raw)
                if command.data.session_id != identifier or command.event not in {"user_message", "interrupt_requested"}:
                    raise ValueError()
                text = (command.data.text if command.event == "user_message" else command.data.new_input) or ""
                text = text.strip()
                if command.event == "user_message" and not text: raise ValueError()
            except (ValidationError, ValueError):
                queue.put_nowait({"event": "chat_error", "data": {"code": "validation_error", "message": "Send a valid chat message of at most 2,000 characters."}})
                continue
            await service.command(identifier, actor, command.event, text)

    async def auth_watch():
        while True:
            await asyncio.sleep(15)
            try:
                verified = await asyncio.to_thread(get_current_user, token)
                if owner(verified) != actor: raise ValueError()
            except (HTTPException, ValueError):
                await socket.close(code=4401); return

    tasks = []
    try:
        snapshot = await asyncio.to_thread(service.store.snapshot, identifier, actor)
        await socket.send_json({"event": "session_snapshot", "data": snapshot})
        tasks = [asyncio.create_task(fn()) for fn in (send, receive, auth_watch)]
        await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        room.subscribers.discard(queue)
        for task in tasks: task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        service.cleanup(identifier)
        try: await socket.close()
        except (RuntimeError, WebSocketDisconnect): pass
