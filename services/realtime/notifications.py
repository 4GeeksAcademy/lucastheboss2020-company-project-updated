"""JWT-authenticated SSE with heartbeat, durable replay and bounded batches."""
import asyncio
import time
from fastapi import APIRouter, Depends, Request, Query, HTTPException
from fastapi.responses import StreamingResponse
from backend.auth import get_current_user
from services.database import engine
from services.rfp_intake.router import owner
from .events import arrivals, latest, frame

router = APIRouter(tags=["Real-time RFP notifications"])


def get_engine():
    return engine


@router.get("/rfp/events")
async def notifications(request: Request, after: int | None = Query(None, ge=0),
                        user: dict = Depends(get_current_user), db=Depends(get_engine)):
    actor = owner(user)
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    # Fresh connections start at the current tail; reconnects explicitly replay.
    cursor = after if after is not None else await asyncio.to_thread(latest, db, actor)
    if cursor > await asyncio.to_thread(latest, db, actor):
        raise HTTPException(409, "Notification cursor is ahead of this account. Reconcile the ticket list.")

    async def stream():
        nonlocal cursor
        yield frame("stream_ready", {"cursor": cursor})
        checked = time.monotonic()
        heartbeat = checked
        while not await request.is_disconnected():
            current = time.monotonic()
            if current - checked >= 15:
                try:
                    refreshed = await asyncio.to_thread(get_current_user, token)
                    if owner(refreshed) != actor:
                        break
                except HTTPException:
                    yield frame("auth_expired", {"message": "Sign in again to receive notifications."})
                    break
                checked = current
            rows = await asyncio.to_thread(arrivals, db, actor, cursor)
            for identifier, payload in rows:
                yield frame("rfp_ticket_created", payload, identifier)
                cursor = identifier
            if current - heartbeat >= 10:
                yield ": keepalive\n\n"
                heartbeat = current
            await asyncio.sleep(1 if len(rows) < 100 else 0)
    return StreamingResponse(stream(), media_type="text/event-stream", headers={
        "Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no",
    })
