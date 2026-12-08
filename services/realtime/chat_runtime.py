"""One cancellable producer per session; bounded independent subscribers.

The deployed API uses one process. Database leases prevent duplicate generation
if another process is accidentally started; cross-process delivery is not claimed.
"""
import asyncio
from dataclasses import dataclass, field
from services.agent_harness.policy import SAFE_FALLBACK


@dataclass
class Room:
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    subscribers: set = field(default_factory=set)
    task: asyncio.Task | None = None


class ChatRuntime:
    def __init__(self, store, producer=None):
        self.store = store
        self.producer = producer
        self.rooms = {}

    def room(self, identifier):
        if identifier not in self.rooms:
            if len(self.rooms) >= 200:
                raise RuntimeError("Chat capacity reached")
            self.rooms[identifier] = Room()
        return self.rooms[identifier]

    def publish(self, identifier, event, data):
        room = self.room(identifier)
        message = {"event": event, "data": {"session_id": identifier, **data}}
        for queue in tuple(room.subscribers):
            try:
                queue.put_nowait(message)
            except asyncio.QueueFull:
                # Force slow subscribers to reconnect and rehydrate persisted text.
                room.subscribers.discard(queue)
                while not queue.empty(): queue.get_nowait()
                queue.put_nowait({"event": "resync_required", "data": {"session_id": identifier}})

    def cleanup(self, identifier):
        room = self.rooms.get(identifier)
        if room and not room.subscribers and (not room.task or room.task.done()):
            self.rooms.pop(identifier, None)

    async def command(self, identifier, owner, event, text):
        room = self.room(identifier)
        async with room.lock:
            if event == "interrupt_requested":
                if room.task and not room.task.done():
                    room.task.cancel()
                    try: await room.task
                    except asyncio.CancelledError: pass
                if not text: return
            elif room.task and not room.task.done():
                self.publish(identifier, "chat_error", {"code": "generation_busy", "message": "Stop the current reply before sending another message."})
                return
            await self.start(identifier, owner, text)

    async def start(self, identifier, owner, text):
        from services.security.rate_limit import check_budget
        from fastapi import HTTPException
        try:
            await asyncio.to_thread(check_budget, owner, "ai")
        except HTTPException as exc:
            self.publish(identifier, "chat_error", {"code": "budget_unavailable", "message": exc.detail})
            return
        claimed = await asyncio.to_thread(self.store.begin, identifier, owner, text)
        if not claimed:
            self.publish(identifier, "chat_error", {"code": "generation_busy", "message": "This session already has an active generation. Reconnect to restore it."})
            return
        generation, message_id, user_message_id = claimed
        self.publish(identifier, "generation_started", {"generation_id": generation, "message_id": message_id,
                     "user_message_id": user_message_id, "text": text})
        self.room(identifier).task = asyncio.create_task(self.generate(identifier, owner, text, generation, message_id))

    async def generate(self, identifier, owner, question, generation, message_id):
        answer, sequence = "", 0
        async def emit(token):
            nonlocal answer, sequence
            if not token: return
            answer += token; sequence += 1
            # Persist before publishing: a snapshot cannot omit a visible chunk.
            if not await asyncio.to_thread(self.store.save, identifier, generation, message_id, answer, sequence):
                raise asyncio.CancelledError()
            self.publish(identifier, "token_chunk", {"message_id": message_id, "generation_id": generation,
                         "token": token, "sequence": sequence})
        status = "completed"
        try:
            async with asyncio.timeout(120):
                if self.producer:
                    result = await self.producer(question, emit)
                else:
                    from mcps.agent import create_agent_graph
                    snapshot = await asyncio.to_thread(self.store.snapshot, identifier, owner)
                    # Presentation history is durable but never creates authorization
                    # or silently becomes trusted operational memory.
                    history = [m for m in snapshot["messages"][:-2] if m["status"] == "completed"][-12:]
                    result = await create_agent_graph(stream_sink=emit, history=history).ainvoke({"question": question})
                final = result.get("answer", "")
                if not answer:
                    await emit(final or SAFE_FALLBACK)
                elif final != answer:
                    # Replace provisional text if the final whole-answer gate blocks.
                    answer = final or SAFE_FALLBACK
                    await asyncio.to_thread(self.store.save, identifier, generation, message_id, answer, sequence)
                    self.publish(identifier, "message_replaced", {"message_id": message_id, "text": answer})
        except asyncio.CancelledError:
            status = "interrupted"
        except Exception:
            status = "failed"
            self.publish(identifier, "chat_error", {"code": "generation_failed", "message": "The reply could not finish. You can try again."})
        finally:
            await asyncio.to_thread(self.store.save, identifier, generation, message_id, answer, sequence, status)
            self.publish(identifier, "generation_interrupted" if status == "interrupted" else "generation_completed",
                         {"message_id": message_id, "generation_id": generation, "status": status})
            asyncio.get_running_loop().call_soon(self.cleanup, identifier)
