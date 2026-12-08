# Milestone 10: TrackFlow real-time communication

Status: implementation authorized by the user's subsequent "start implementation" request. Both parts are implemented on this branch; verification and delivery evidence are recorded under docs/realtime/README.md.
Requested branch: Milestone-10, used for both parts. Prepared 2026-12-07.

## Repository baseline and outstanding submission

Before creating this branch, origin/main and origin/Milestone-9 were fetched and compared. There were no open pull requests. Milestone-9 has 17 pushed commits absent from main; main has 13 merge-only commits absent from Milestone-9. PR #42 was merged before those 17 commits. They include presentation workflow, login and Codespace recovery fixes. Milestone-10 therefore starts at origin/Milestone-9 (3278e10a468e8f8f85e2e83bda0109396aebb8dd) to retain these changes. No PR or merge was performed.

Outstanding previous-work comparison:
https://github.com/4GeeksAcademy/lucastheboss2020-company-project-updated/compare/main...Milestone-9

The course asks for an independent PR for each part. Keep the requested single branch name: complete part 1, prepare its PR for the user; after the user merges it, synchronize the same branch with main before part 2's PR. Do not represent two simultaneous PRs from the same head/base as independent submissions. Resolve the outstanding Milestone-9 PR first so Milestone-10 reviews contain only the intended changes. The user retains control of PR creation/merging/submission.

## Sources

Part 1: Real-Time Systems: SSE Notifications (Part 1 of 2)
https://github.com/4GeeksAcademy/ai-engineering-syllabus/blob/main/content/projects/ai-eng-real-time-notification/README.md

Part 2: Real-Time Systems: WebSocket Chat Streaming (Part 2 of 2)
https://github.com/4GeeksAcademy/ai-engineering-syllabus/blob/main/content/projects/ai-eng-real-time-communication/README.md

Company briefings are reproduced below. The source READMEs and both briefings were read before planning. Do not use solution guides as project instructions.

## Implementation plan: part 1

1. Extend the existing RFP pipeline and backoffice, preserving canonical ticket IDs, ownership, existing statuses, retry behavior and business rules. No new model calls belong in the notification layer.
2. Reconcile the existing upload-created analyzing ticket with the briefing's valid-RFP notification trigger. Currently the classifier and extraction run in the worker, and store.finish persists accepted metadata while advancing to intake_complete. Introduce a durable, unique accepted-RFP arrival event at the verified workflow boundary, with the initial analyzing snapshot and available validated metadata; do not notify for discarded documents or fabricate a current status. This lifecycle adjustment must be explicitly tested so late classification does not cause misleading or duplicate arrivals.
3. Use a transactional event/outbox record and a worker/API-compatible broker or database-backed event feed. An in-memory publisher alone cannot connect the separate Celery process to the API. The durable record remains authoritative if delivery is retried or the broker restarts.
4. Add an authenticated SSE endpoint using the same backoffice JWT. Enforce the existing visibility/ownership rules for every event and replay. Emit named rfp_ticket_created events with direct JSON ticket fields, unique event IDs, text/event-stream headers, anti-buffering headers and comment heartbeats. Never include PDF text or full department drafts.
5. Implement bounded event replay by cursor with stable ordering, or an explicit authenticated reconciliation path when the cursor is too old. Fetch streaming clients must send the cursor themselves on reconnect. Deduplicate by event/ticket ID. Retry with bounded exponential backoff and jitter; abort/re-authenticate appropriately on authorization failures.
6. Add one shared authenticated fetch/ReadableStream client per relevant mounted UI/session, incremental SSE parsing across split network chunks, cleanup on navigation/logout, and visible connection states. Show a new-RFP badge/toast and merge the relevant row into the existing list without a full refresh for each event. Respect pagination and filters.
7. Verify real wire format, invalid/missing/expired JWT, ownership isolation, discarded documents, retry idempotency, commit/broker failures, concurrent arrivals, disconnect/replay and duplicate suppression. Exercise browser reconnection and multi-client fanout, including a measured 50-client check if required by the evaluation. Document SSE versus WebSocket and recovery tradeoffs.

## Implementation plan: part 2

1. Integrate the secured first-line CX agent in mcps/agent.py, not the legacy unrelated graph or the knowledge assistant as a substitute. Existing /agent/query invokes this graph but no dedicated first-line CX browser chat was found in the inspected backoffice UI. Add the smallest chat surface inside the existing backoffice application and reuse its navigation/authentication conventions.
2. Persist ChatSession ownership, agent_id=first_line_cx, status and messages with stable IDs. Derive user/client permissions from trusted server identity, never client-provided grants. Preserve partial assistant messages with interrupted status. Use the same session/thread ID for reconnect and any graph checkpoint; keep prompt history scoped and sanitized, respecting the existing deliberate restrictions on raw-message memory and tool grants.
3. Add a persistent authenticated WebSocket per session. Browser clients should authenticate with a first frame over TLS, within a short timeout, rather than placing bearer tokens in logged URLs. Reject unauthorized sockets before returning snapshots or running a model. Validate Origin, frame schemas, limits and session ownership; apply the existing model budget checks.
4. Implement session_snapshot, user_message, token_chunk, interrupt_requested, generation_interrupted and generation_completed contracts from the briefing. Include stable message/generation identifiers as compatible extensions so stale frames cannot leak into a new turn.
5. Decouple the session generation task from subscriber delivery with pub/sub, bounded queues, cleanup and one generation owner per session. Two tabs subscribing to the same session must not cause two provider calls. If multiple API workers are supported, coordinate ownership through the existing shared infrastructure rather than process-local locks alone.
6. Adapt the existing provider/graph path to emit genuine model tokens; do not split a completed answer to simulate streaming. The current secured graph uses ainvoke and validates full outputs/evidence after generation. Resolve this explicitly: keep input/tool authorization and evidence gates intact, add streaming-aware safe release checks, and never bypass final output safeguards. Whole-answer-only checks require a documented staging/release policy; do not claim such a buffered path is live streaming. Test the streaming safety design before exposing model text. Preserve RAG/MCP routing and safe fallbacks.
7. Run the socket receive loop independently of the producer so interrupt_requested can cancel the generation and upstream provider immediately. Persist the visible partial reply, emit generation_interrupted once, reject any subsequent old-generation chunks, and use new_input to start a new message/turn in the same session. This is generation cancellation, not a LangGraph human-in-the-loop pause.
8. Update the chat incrementally with connection indicators and Stop/redirect controls. On reconnect, reauthenticate and load the authoritative session snapshot/history before applying live chunks. Handle reconnect during an active generation without starting a duplicate model request.
9. Test every event, authorization/ownership, real incremental provider chunks, Stop and redirect races, no old tokens after cancellation, partial-message persistence, reconnect snapshots/history, two-subscriber fanout with one producer, slow clients, logout cleanup, budget limits and guardrail regression. Run a real-provider browser demonstration separately from deterministic contract tests; report credentials/runtime blockers honestly.

## Completion and delivery

Implement and verify part 1 before part 2. Keep changes in the existing monorepo services, UI and tests. Use uv add for necessary Python dependencies and retain established structure. Run focused backend tests, npm run typecheck, and production build when App Router changes; check the actual browser flow and existing RFP/knowledge/MCP security regression paths. Record reproducible demonstration steps, design answers, known limitations and a requirement-by-requirement evidence checklist for each part. Do not claim implementation or tests complete while this document is only a plan.

## Original company briefing: part 1

Source: https://raw.githubusercontent.com/4GeeksAcademy/ai-engineering-syllabus/main/content/contexts/real-time-notification/trackflow-BRIEFING.md

# BRIEFING — TrackFlow: Real-Time Systems (Part 1)

> This document applies to Part 1 of this project. It assumes your multi-agent RFP generation system is already working — this isn't a redesign of that system, just adding real-time notification on top of it.

## 1. Introduction

The RFP ticket is opened by **Miguel Torres's** team, Commercial Director — they're the ones who today find out about a new proposal by checking the dashboard on their own. They're who will see the real-time notification you're building in this part.

## 2. The RFP Ticket You're Notifying About

Reuse exactly the same entities you already defined for the RFP system:

- **Ticket**: `ticket_id`, `rfp_id`, `status` (`analyzing`, `intake_complete`, `drafting`, `under_evaluation`, `waiting_for_approval`, `done`, `discarded`)
- **RFP metadata**: `client_name`, `client_country`, `services_requested`, `monthly_volume`, `deadline`, `budget_range`, `departments_needed`

The real-time notification must fire the exact moment a new ticket enters the system with `status = analyzing` — meaning the document was classified as a valid RFP and the flow starts processing it.

## 3. Suggested SSE wire format for `rfp_ticket_created`

SSE uses a named `event:` line and a JSON `data:` body (ticket fields only — not a nested `{"event","data"}` envelope):

```text
event: rfp_ticket_created
data: { "ticket_id": "tkt_0225", "rfp_id": "rfp_0071", "client_name": "Northline Apparel", "client_country": "US", "services_requested": ["warehouse", "lastmile"], "status": "analyzing", "created_at": "2026-07-24T14:32:00Z" }

```

You don't need to include the full document content or the per-department sections — just enough for whoever is watching the dashboard to know what arrived and decide whether it needs their attention now.

## 4. Optional Case, Grounded in Real TrackFlow Data

If you decide to implement the README's optional case, here are two starting points already defined for your company — you don't need to invent the threshold:

- **Business metric threshold alert**: TrackFlow already has this rule defined — if the delivery SLA falls below 90% in either country, Thomas (CEO) and Ana (Warehouse Operations) are notified immediately. You can emit an `sla_threshold_alert` event when your reporting pipeline detects this condition.
- **Agent escalation**: TrackFlow's Customer Experience team already has this rule defined — sentiment detection identifies frustrated customers before they escalate and automatically assigns them to a senior agent. You can emit a `ticket_escalated_to_senior` event with at least `ticket_id` and the reason for escalation.

## 5. Constraints

- Field names must exactly match what you already used in the RFP system — don't invent new names for the same entities.
- Part 2 (WebSocket chat) lives under `real-time-communication/` — do **not** copy the RFP `Ticket` schema into that BRIEFING; reuse naming discipline only.


## Original company briefing: part 2

Source: https://raw.githubusercontent.com/4GeeksAcademy/ai-engineering-syllabus/main/content/contexts/real-time-communication/trackflow-BRIEFING.md

# BRIEFING — TrackFlow: Real-Time Systems (Part 2)

> It assumes your existing support agent is already working — this isn't a redesign of that agent, just changing the channel it talks to the user through.

## 1. Introduction

The request comes from **Valentina Cruz's** area, Customer Experience — the team that runs the first-line CX agent for tracking, returns, and frequent questions. Today a client sends a message, waits, and gets the full answer in one shot. If the agent is answering the wrong intent (tracking when they meant a return), they can't redirect it until the reply finishes. Valentina turned that into a ticket: stream the answer token by token and let the client interrupt mid-response so the chat feels like a real conversation. The people who will use what you build are the **clients** (B2B brands and B2C parcel recipients) chatting with that agent.

## 2. Which Agent You're Connecting

The agent you're exposing over WebSocket is the **First-line CX agent** from Valentina Cruz's area: the one that currently resolves tracking queries, return status, and frequent questions. Don't change its logic or its tools — only the channel it talks to the user through.

## 3. Chat Session Entity

- **ChatSession**: `session_id`, `agent_id` (`first_line_cx`), `user_id` (the client chatting), `client_id`, `status` (`active`, `interrupted`, `closed`), `created_at`

Use `session_id` (and the same value as LangGraph `thread_id` if you checkpoint) on the WebSocket handshake so a reconnect can rehydrate the conversation.

Authenticate the WebSocket with the **same JWT** as the backoffice API (and Part 1 SSE). Prefer `?token=` on the URL and/or a first client auth frame — reject before chat events if missing or invalid.

## 4. Suggested Events Over the WebSocket

Use explicit event names and structured payloads (same naming discipline as Part 1 — not the same RFP/SSE schemas):

```json
{"event": "token_chunk", "data": {"session_id": "chat_0219", "token": "Your", "sequence": 7}}
{"event": "interrupt_requested", "data": {"session_id": "chat_0219", "new_input": "wait, I want to make a return, not track my order"}}
{"event": "generation_interrupted", "data": {"session_id": "chat_0219", "message_id": "msg_0449", "status": "interrupted"}}
{"event": "generation_completed", "data": {"session_id": "chat_0219", "message_id": "msg_0450"}}
{"event": "session_snapshot", "data": {"session_id": "chat_0219", "messages": []}}
{"event": "user_message", "data": {"session_id": "chat_0219", "text": "..."}}

```

Also support reconnect rehydrate (`session_snapshot`) and inbound user turns (`user_message`) — required for handshake restore and chat input.

## 5. Pub/Sub Pattern

Use one channel per session (for example, `chat.<session_id>`) so the producer (the agent generating tokens) stays decoupled from the consumers (subscribed WebSocket connections). Redis isn't required for this deliverable — an in-memory mechanism is acceptable if your implementation runs in a single process.

## 6. Constraints

- Field and entity names for the chat session must match this BRIEFING — don't invent parallel ids for the same session.
- Do not mix Part 1 RFP ticket notification payloads into the WebSocket chat contract.
