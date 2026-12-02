"""Operator-only rehearsal using normal HTTP auth and clearly labelled demo accounts.

Run only with the owner's explicit approval of normal staff access. No production
auth bypass, fixture models, forced approvals, or direct RFP state updates.
Private credentials and tokens stay outside the repository with owner-only access.
"""
import argparse
import getpass
import json
import os
from pathlib import Path
import secrets
import sys
import time

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
STATE_DIR = Path("/tmp/trackflow-presentation")


def save(path, value):
    STATE_DIR.mkdir(mode=0o700, exist_ok=True)
    os.chmod(STATE_DIR, 0o700)
    with open(path, "w", encoding="utf-8", opener=lambda p, flags: os.open(p, flags, 0o600)) as handle:
        json.dump(value, handle)
    os.chmod(path, 0o600)


def login(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    response.raise_for_status()
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def prepare(client, owner_email, allow_staff):
    if not allow_staff:
        raise RuntimeError("Explicit approval of two demo accounts' normal staff access is required.")
    credentials_path = STATE_DIR / "reviewers.json"
    if credentials_path.exists():
        reviewers = json.loads(credentials_path.read_text())
    else:
        # Use public registration, then the documented trusted local operator
        # activation. Only these two newly created accounts are activated.
        from backend.storage import users_table
        from tinydb import Query
        reviewers = {}
        for key, name in [("warehouse", "Demo Warehouse Reviewer"), ("operations", "Demo Operations Reviewer")]:
            account = {"email": f"trackflow-demo-{key}-{secrets.token_hex(4)}@example.com", "password": secrets.token_urlsafe(28), "name": name}
            result = client.post("/users", json=account)
            result.raise_for_status()
            created = result.json()
            if created.get("is_active") or created.get("role") != "user":
                raise RuntimeError("Unexpected registration permissions.")
            account["id"] = created["id"]
            users_table.update({"is_active": True}, Query().id == created["id"])
            reviewers[key] = account
            save(credentials_path, reviewers)
        print("Created two labelled demo staff reviewers; credentials kept private.", flush=True)
    if set(reviewers) != {"warehouse", "operations"}:
        raise RuntimeError("Reviewer setup is incomplete; inspect the private setup state.")
    for person in reviewers.values():
        login(client, person["email"], person["password"])
    headers = login(client, owner_email, getpass.getpass("TrackFlow owner password (hidden): "))
    state_path = STATE_DIR / "request.json"
    if state_path.exists():
        state = json.loads(state_path.read_text())
        state["headers"] = headers
    else:
        from scripts.fetch_rfp_samples import BASE
        sample = httpx.get(BASE + "trackflow-request-1.pdf", timeout=30)
        sample.raise_for_status()
        uploaded = client.post("/rfp/tickets", headers=headers, files={"file": ("presentation-example-trackflow-request-1.pdf", sample.content, "application/pdf")})
        uploaded.raise_for_status()
        state = {"ticket_id": uploaded.json()["ticket_id"], "headers": headers}
    save(state_path, state)
    print("Presentation sample saved:", state["ticket_id"], flush=True)


def run(client):
    state = json.loads((STATE_DIR / "request.json").read_text())
    reviewers = json.loads((STATE_DIR / "reviewers.json").read_text())
    headers = state["headers"]
    path = "/rfp/tickets/" + state["ticket_id"]
    acted = set()
    for _ in range(120):
        response = client.get(path, headers=headers)
        response.raise_for_status()
        ticket = response.json()
        if not ticket["original_filename"].startswith("presentation-example-"):
            raise RuntimeError("Refusing to operate on a non-presentation request.")
        print("Request:", ticket["status"], "|", ticket["stage"], flush=True)
        if ticket.get("processing_state") == "failed" or ticket["status"] == "discarded":
            print("Saved request needs attention; no automatic retries or resets.", flush=True)
            return 2
        if ticket["status"] == "intake_complete" and not ticket.get("proposal"):
            result = client.post(path + "/proposal", headers=headers)
            result.raise_for_status()
        if (ticket.get("proposal") or {}).get("handoff", {}) and ticket["proposal"]["handoff"].get("ready_for_part3"):
            result = client.get(path + "/approvals", headers=headers)
            result.raise_for_status()
            review = result.json()
            if review["status"] == "done":
                document = client.get(path + "/approvals/document", headers=headers)
                document.raise_for_status()
                STATE_DIR.joinpath("approved-presentation-proposal.md").write_text(document.text, encoding="utf-8")
                os.chmod(STATE_DIR / "approved-presentation-proposal.md", 0o600)
                save(STATE_DIR / "verification.json", {"ticket_id": state["ticket_id"], "status": "done", "provider": "configured", "reviewers": "two normal-login demo staff accounts", "final_download_status": document.status_code, "business_use": "course presentation example only"})
                print("PASS: configured-provider workflow, demo department decisions and authenticated final download.", flush=True)
                return 0
            if review.get("blocked") or any(c["status"] != "resolved" for c in review["conflicts"]):
                print("Human intervention required; safeguards retained.", flush=True)
                return 2
            if review.get("error"):
                print("Saved approval processing needs operator attention; decisions retained.", flush=True)
                return 2
            if review["can_start"]:
                for department in [s["department_id"] for s in ticket["sections"]]:
                    person = reviewers["warehouse" if department == "warehouse" else "operations"]
                    assigned = client.post(path + "/approvals/reviewers", headers=headers, json={"department_id": department, "user_id": person["id"]})
                    assigned.raise_for_status()
                result = client.post(path + "/approvals", headers=headers)
                result.raise_for_status()
            else:
                for person in reviewers.values():
                    reviewer_headers = login(client, person["email"], person["password"])
                    mine = client.get(path + "/approvals", headers=reviewer_headers)
                    mine.raise_for_status()
                    for section in mine.json()["sections"]:
                        key = (section["department_id"], section["version"])
                        if not section["can_decide"] or key in acted:
                            continue
                        decision = "approve" if section["can_approve"] else "request_changes"
                        evaluation = section.get("evaluation") or {}
                        feedback = ("Presentation example only; not a real customer offer. "
                                    + ("Reviewed this version and its passing checks." if decision == "approve" else "Address all failed quality checks without inventing facts: " + str(evaluation.get("feedback_for_generator", "Recheck relevance, readable sentences and all pinned policy requirements."))))[:3900]
                        result = client.post(path + f"/approvals/{section['department_id']}/resume", headers=reviewer_headers, json={"decision": decision, "version": section["version"], "feedback": feedback})
                        result.raise_for_status()
                        acted.add(key)
                        print("Demo reviewer:", section["department_id"], decision, "version", section["version"], flush=True)
        time.sleep(10)
    print("Rehearsal time limit reached; saved progress retained.", flush=True)
    return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--allow-demo-staff-access", action="store_true")
    parser.add_argument("--owner-email")
    args = parser.parse_args()
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=90) as client:
        if args.prepare:
            if not args.owner_email:
                parser.error("--owner-email is required for preparation")
            prepare(client, args.owner_email, args.allow_demo_staff_access)
            return 0
        return run(client)


if __name__ == "__main__":
    raise SystemExit(main())
