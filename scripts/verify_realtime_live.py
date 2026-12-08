"""Trusted local operator smoke test against the running API; never prints JWTs.

Run in the Codespace: .venv/bin/python -m scripts.verify_realtime_live --email <active staff email>
Creates a clearly labelled test conversation using normal same-JWT HTTP/WS auth.
It cannot grant order permissions or approve business actions.
"""
import argparse
import asyncio
import json
import time
from pathlib import Path
import httpx
from dotenv import load_dotenv
from websockets.asyncio.client import connect


async def verify(email):
    load_dotenv("backend/.env")
    from backend.auth import create_access_token
    from backend.services import get_user_by_email
    user = get_user_by_email(email)
    if not user or not user.get("is_active"):
        raise RuntimeError("An existing active staff account is required.")
    token = create_access_token(str(user.get("user_uuid") or user.get("id")))
    headers = {"Authorization": "Bearer " + token}
    evidence = {"kind": "live-provider smoke", "events": []}
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", headers=headers, timeout=20) as client:
        response = await client.post("/agent/chats")
        response.raise_for_status()
        identifier = response.json()["session_id"]
        evidence["session_id"] = identifier
        path = "ws://127.0.0.1:8000/agent/chats/" + identifier + "/ws"
        async with connect(path, origin="http://localhost:3000", max_size=65536) as socket:
            await socket.send(json.dumps({"event": "authenticate", "data": {"token": token}}))
            snapshot = json.loads(await socket.recv())
            assert snapshot["event"] == "session_snapshot"
            await socket.send(json.dumps({"event": "user_message", "data": {
                "session_id": identifier, "text": "Live verification: explain TrackFlow warehouse logistics services and their operational limitations in detail, using the indexed company sources."}}))
            original = None
            interrupted = False
            redirected = None
            start = time.monotonic()
            chunks = 0
            while time.monotonic() - start < 150:
                event = json.loads(await asyncio.wait_for(socket.recv(), 125))
                data, name = event["data"], event["event"]
                evidence["events"].append({"event": name, "generation_id": data.get("generation_id"),
                                           "sequence": data.get("sequence"), "elapsed": round(time.monotonic()-start, 3)})
                if name == "generation_started":
                    if original is None: original = data["generation_id"]
                    else: redirected = data["generation_id"]
                if name == "token_chunk" and data["generation_id"] == original:
                    assert not interrupted, "Old tokens continued after interruption"
                    chunks += 1
                    if chunks == 1:
                        await socket.send(json.dumps({"event": "interrupt_requested", "data": {
                            "session_id": identifier, "new_input": "Instead, explain TrackFlow's returns policy in Spain with citations."}}))
                if name == "generation_interrupted":
                    interrupted = True
                    assert data["generation_id"] == original
                if name == "generation_completed":
                    if data["generation_id"] == original:
                        raise AssertionError("Original completed before interruption could abort it; repeat with a longer live answer")
                    assert data["generation_id"] == redirected and data["status"] == "completed"
                    break
            assert interrupted and redirected and chunks
        async with connect(path, origin="http://localhost:3000") as socket:
            await socket.send(json.dumps({"event": "authenticate", "data": {"token": token}}))
            restored = json.loads(await socket.recv())
            replies = [m for m in restored["data"]["messages"] if m["role"] == "assistant"]
            assert [m["status"] for m in replies] == ["interrupted", "completed"]
            assert replies[0]["text"] and replies[1]["text"]
            evidence["reconnect_history_restored"] = True
            evidence["partial_reply_kept"] = True
            evidence["redirected_reply_completed"] = True
    destination = Path("/tmp/milestone10-live-evidence.json")
    destination.write_text(json.dumps(evidence, indent=2))
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    asyncio.run(verify(parser.parse_args().email))
