"""Upload one labelled demonstration PDF through the real RFP workflow.

Uses existing configured classification, extraction and worker. This script adds
no model calls to the notification layer. No proposal generation or approval.
"""
import argparse
import asyncio
import io
import json
import time
from pathlib import Path
import httpx
from dotenv import load_dotenv
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject


def demo_pdf():
    lines = [
        "DEMONSTRATION - Milestone 10 notification verification",
        "Northline Demo Apparel requests a logistics proposal from TrackFlow.",
        "We are an e-commerce fashion brand based in Los Angeles, United States.",
        "We request warehouse storage, picking and packing for 5000 orders per month.",
        "We already have our own delivery carrier and do not request delivery or returns services.",
        "Please involve the warehouse department only. Our budget and deadline are not yet decided.",
    ]
    writer = PdfWriter(); page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
    page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
    commands = ["BT /F1 10 Tf 40 750 Td 18 TL"]
    for line in lines:
        commands.append("(" + line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") + ") Tj T*")
    commands.append("ET")
    content = DecodedStreamObject(); content.set_data("\n".join(commands).encode("ascii"))
    page[NameObject("/Contents")] = writer._add_object(content)
    output = io.BytesIO(); writer.write(output)
    return output.getvalue()


async def verify(email):
    load_dotenv("backend/.env")
    from backend.auth import create_access_token
    from backend.services import get_user_by_email
    user = get_user_by_email(email)
    if not user or not user.get("is_active"): raise RuntimeError("An active staff account is required")
    token = create_access_token(str(user.get("user_uuid") or user.get("id")))
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000", headers={"Authorization": "Bearer " + token}, timeout=120) as client:
        async with client.stream("GET", "/rfp/events") as stream:
            stream.raise_for_status()
            lines = stream.aiter_lines()
            async for line in lines:
                if line.startswith("data: "):
                    cursor = json.loads(line[6:])["cursor"]; break
            upload = await client.post("/rfp/tickets", files={"file": ("milestone10-notification-demo.pdf", demo_pdf(), "application/pdf")})
            upload.raise_for_status()
            ticket = upload.json()["ticket_id"]
            start = time.monotonic()
            event_name = None
            async for line in lines:
                if line.startswith("event: "): event_name = line[7:]
                if event_name == "rfp_ticket_created" and line.startswith("data: "):
                    payload = json.loads(line[6:])
                    if payload["ticket_id"] == ticket:
                        evidence = {"kind": "real PDF upload and configured intake worker", "ticket_id": ticket,
                                    "event": event_name, "payload": payload,
                                    "arrival_seconds": round(time.monotonic()-start, 3), "cursor_before": cursor}
                        break
                if time.monotonic()-start > 115: raise RuntimeError("No valid-RFP notification within the verification window")
        # Reconnect before the arrival; the same durable event must replay once.
        async with client.stream("GET", "/rfp/events", params={"after": cursor}) as replay:
            count = 0
            async for line in replay.aiter_lines():
                if line.startswith("data: ") and json.loads(line[6:]).get("ticket_id") == ticket:
                    count += 1; break
            assert count == 1
            evidence["replay_after_disconnect"] = True
        for _ in range(40):
            detail = await client.get("/rfp/tickets/" + ticket); detail.raise_for_status()
            status = detail.json()["status"]
            if status != "analyzing": break
            if detail.json()["processing_state"] == "failed": raise RuntimeError("Intake requires attention")
            await asyncio.sleep(2)
        assert status == "intake_complete", "Intake did not complete normally"
        evidence["final_intake_status"] = status
        Path("/tmp/milestone10-rfp-live-evidence.json").write_text(json.dumps(evidence, indent=2))
        print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--email", required=True)
    asyncio.run(verify(parser.parse_args().email))
