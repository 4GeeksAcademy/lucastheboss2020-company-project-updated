# Milestone 10: real-time RFP notifications and first-line CX chat

Both parts extend the existing monorepo on `Milestone-10`. No PR, merge or course submission was performed. Company briefings and the original plan are in `Contexts/CONTEXT_MILESTONE_10.md`.

## Part 1 — SSE notifications

`GET /rfp/events` uses the existing backoffice bearer JWT. The UI consumes it through the existing `/api/backend` rewrite with `fetch` and `ReadableStream`, not EventSource. Invalid authentication receives no business events. Streams revalidate account/token access every 15 seconds; heartbeats are emitted every 10 seconds. Responses use `text/event-stream`, `Cache-Control: no-cache, no-transform` and `X-Accel-Buffering: no`.

The **existing classifier** calls the arrival hook only after accepting a customer RFP and verifying its evidence. The notification code makes no model calls. The hook persists one `realtime_rfp_arrival` per canonical ticket, while its actual status is still `analyzing`, before extraction and department processing. Rejected PDFs emit nothing. Retries and stale worker leases cannot create a second arrival. The small payload deliberately contains only the required `ticket_id`, `rfp_id`, initial `status` and `created_at`; metadata may not exist at classification time. The UI fetches that individual ticket for display rather than treating its initial event snapshot as its current workflow state.

```text
id: 1
event: rfp_ticket_created
data: {"ticket_id":"…","rfp_id":"…","status":"analyzing","created_at":"…"}

```

The database is the shared durable delivery layer between the separate Celery worker and API. PostgreSQL transaction-scoped advisory locking orders event ID allocation through commit, preventing a cursor from skipping a late-committing lower ID. Reads are owner-scoped, ordered, limited to 100 per batch and polled once per second. There is no broker publish/commit gap. An outage causes the accepted workflow boundary to retry rather than silently lose an event.

Fresh connections obtain a tail cursor and reconcile the list once. Reconnects send the last acknowledged ID through `?after=` and replay later events. Fetch clients must explicitly send this cursor. The client acknowledges after handling an event, deduplicates arrivals by `ticket_id`, preserves pagination and fetches only the arriving ticket. Existing active workflow details remain refreshed separately. Disconnects show a visible retry state and use exponential backoff (1, 2, 4, 8, 16, 30 seconds plus jitter). Invalid credentials stop retries with a sign-in message. A cursor ahead of this account returns 409 and triggers reconciliation. Logout/navigation aborts the reader and pending retry. Events are currently retained in the database; introduce an explicit retention/reconciliation policy before pruning them.

### Design answers

- Each browser has its own authenticated HTTP connection and cursor. They share durable event storage, not one reader whose messages could be consumed by another browser. Existing owner visibility is preserved: staff do not suddenly gain access to other staff members' private RFPs.
- Fifty concurrent actual ASGI SSE connections are covered by the wire/fanout test. At that size the one-second database feed implies roughly 50 stream queries per second, plus connection/setup queries. This is a tested fanout scenario, not a production load certification; larger deployments should add a shared notification wakeup mechanism while retaining the durable cursor log.
- Recovery combines durable replay and a single reconnect reconciliation. Stable event/ticket IDs prevent duplicate alerts and rows. No full-list fetch is required for each arrival.
- SSE fits one-way arrival notifications and ordinary HTTP authentication. Ticket actions remain normal authenticated HTTP calls. Continuous bidirectional chat and interruption require WebSockets, which is why Part 2 uses a different transport and schema.

## Part 2 — WebSocket CX chat

Open **Tools → CX chat**, `/uis/backoffice/cx-chat`. This connects the existing secured first-line CX graph in `mcps/agent.py`; the Knowledge Assistant remains a separate existing screen. The current application's authenticated principals are staff. The UI labels that boundary explicitly; it does not invent customer identities or order grants. Customer-specific tracking remains fail-closed until a trusted customer/order ownership source is integrated, exactly as in the existing agent API.

- `POST /agent/chats` creates a same-JWT, owner-scoped session.
- `GET /agent/chats/{session_id}` returns that owner's saved conversation.
- `WS /agent/chats/{session_id}/ws` binds the connection to that existing session. Its first frame must be `{"event":"authenticate","data":{"token":"<backoffice JWT>"}}`, within 10 seconds. No JWT appears in URLs, logs or saved messages. Origin checks and periodic token/account checks remain enforced.
- The snapshot is sent before live queue consumption. Message IDs and monotonic per-message sequences deduplicate snapshot/live overlap. Sharing the displayed session URL with another tab signed into the **same authorized account** subscribes to the same generation; the URL confers no authorization itself.
- Required fields: `session_id`, `agent_id=first_line_cx`, server-resolved `user_id`, `client_id`, `status` and `created_at`. Current staff sessions use `client_id=trackflow-staff`; client-supplied grants or customer identifiers are not accepted.
- Required events: `session_snapshot`, `user_message`, `token_chunk`, `interrupt_requested`, `generation_interrupted`, `generation_completed`. Compatible extensions are `generation_started`, `chat_error`, `message_replaced` and `resync_required`. Frames include stable message/generation IDs when relevant.

The existing grounded knowledge route uses the configured model's genuine asynchronous provider stream. Provider deltas are staged until a cited, policy-complete prefix passes the **same** grounding, country, numeric-evidence, privacy and output checks. Validated groups of original deltas are released while the model is still generating. This is deliberately safer than exposing unchecked raw provider tokens. It adds first-text latency; it does not generate a whole answer and split it to imitate streaming. Some answers may remain buffered until all mandatory policy facts/citations are available. Deterministic refusals and verified MCP tool results can remain atomic. The final whole-answer check remains in the graph and can replace provisional text if needed.

The socket receive loop runs independently of the producer. Stop/redirect cancels the actual task, closes the upstream async provider iterator, persists the partial assistant reply as `interrupted`, emits its completion event, and then starts a new message/generation for `new_input`. No LangGraph HITL pause is used as a substitute for cancellation. Previously approved business workflows still use their existing independent human review.

Messages are persisted before publication. There is one producer per session, shared by bounded subscriber queues; a slow subscriber receives `resync_required`, reconnects and reloads the durable snapshot. A database generation lease prevents duplicate simultaneous claims. An expired lease recovers a crashed producer's partial reply as interrupted. Generations are capped at 120 seconds and sessions at 200 messages. Model quotas remain enforced for each new generation; reconnecting does not start or bill another model call. Prior completed turns are isolated as untrusted, owner-scoped conversation context, never operational memory or resource authorization.

### Design answers and deployment boundary

- WebSockets allow interrupt/new-input commands to arrive while answer chunks are being delivered. The same independent receive loop could not be implemented using only Part 1's one-way SSE connection.
- Two subscribers receive the same producer's events through pub/sub; connecting alone never invokes the model. Queues, generation IDs and snapshot sequences prevent duplication and stale chunks.
- Cancellation stops the model stream. The interrupted reply keeps its own ID and text; the redirected response gets a new ID. Human-in-the-loop graph pauses are separate and unchanged.
- The existing Codespace starts **one API process**, which this in-memory chat hub supports. Durable storage survives restarts. Multi-process/horizontally scaled chat fanout requires a shared pub/sub backplane and distributed cancellation; the database lease alone does not provide cross-process token delivery. Do not deploy multiple API workers while claiming shared-session fanout support.
- Conversation history is owner-restricted but persists in the application database. Set an operational retention/deletion policy before storing real customer chat at scale. This milestone adds no public customer registration or new access grants.

## Verification evidence

- Codespace focused suite: **216 passed** across both real-time test files, RFP intake/API, agent harness and MCP tests, including prevention of unsafe provider suffix disclosure.
- Frontend: **14 tests passed**, including split SSE framing, bounded parsing, progressive backoff and dropped-stream cursor recovery.
- `npm run typecheck` and the production build passed, including the new CX route.
- Actual Codespaces browser: normal sign-in, authenticated WebSocket connection, cited Spain returns/SLA answers, and same-session history restored after reload.
- Live configured-provider interruption: initial token at 5.014 seconds, `generation_interrupted` at 5.117 seconds; a new generation started at 5.186 seconds. No old-generation tokens followed the interruption. The redirected reply completed at 8.779 seconds. Thirteen token-chunk events were delivered across the two generations. Reconnecting restored the nonempty interrupted reply and completed redirected reply.
- Actual PDF upload/worker: demo ticket `3a101c44-0590-48b3-a3d6-2f4cc526819a`, initial `rfp_ticket_created` after 7.138 seconds, real intake ended at `intake_complete`. Reconnecting replayed the durable event. A temporarily offline browser recovered and showed one notification and one Northline Demo Apparel row. Network overrides were removed afterward.
- CI also runs the existing PostgreSQL intake/proposal/approval concurrency checks, security, operational API, source audit and dependency scans. Its first run passed functional/security stages but identified filelock 4.2.10 advisories; the lock and hashed requirements were updated to 4.3.3. Final CI status is recorded in the final delivery update.
- The JavaScript audit also identified the legacy test-tool glob chain. Root-only overrides select patched glob, compatible test-exclude and patched modern minimatch while preserving legacy minimatch consumers. A clean `npm ci`, normal tests, coverage instrumentation, typecheck and production build verify compatibility. All three application package audits report zero vulnerabilities. Use the existing Node 20-or-newer supported development runtime for these test tools.

Reproduce deterministic checks in an isolated test environment:

```bash
DATABASE_URL=sqlite:// REDIS_URL=redis://127.0.0.1:6379/15 \
  .venv/bin/python -m pytest tests/pipelines/test_realtime_notifications.py \
  tests/pipelines/test_realtime_chat.py tests/pipelines/test_rfp_intake.py \
  tests/pipelines/test_rfp_api.py tests/agent_harness tests/mcps -q
npm test
npm run typecheck
npm run build
```

The tests replace model/quota boundaries explicitly and do not silently use fixture answers in production. Separate trusted local operator scripts use the actual running API and configured provider: `python -m scripts.verify_realtime_live --email <active staff email>` and `python -m scripts.verify_rfp_notifications_live --email <active staff email>`. They print only event metadata, never JWTs. The latter creates one clearly labelled demo ticket through a real PDF upload and normal intake worker; it does not generate or approve a proposal. Its existing workflow, not the notification layer, calls the classifier.

### Browser walkthrough

1. Start the existing Codespace services using `bash scripts/start_codespace_secure.sh`; sign in normally.
2. Open RFP proposals and verify **Live notifications connected**. Upload a valid logistics request. Observe the arrival notice and row without refreshing; rejected documents must produce no arrival notice.
3. Disconnect the dashboard tab, submit a different valid demo request, restore the connection and wait for backoff recovery. Check that one notification/row appears, then use Open request.
4. Open Tools → CX chat. Ask a grounded TrackFlow policy question with a country. Watch checked response chunks appear.
5. While a longer answer is generating, choose Stop response, or type a different support question and choose Stop and send. The old partial reply stays visibly interrupted; the new reply appears below it.
6. Reload or reconnect at the same session URL. Saved messages reappear. Open that URL in another same-account tab to observe shared delivery without another model request. A different account must receive 404 rather than its history.

## Delivery checklist

- [x] SSE named wire event, headers and JSON shape; same JWT; no notification-layer model calls.
- [x] Automatic UI notice, targeted ticket update, progressive backoff, replay and duplicate prevention.
- [x] Durable worker/API delivery; rejection, retry, ownership and 50-client wire tests.
- [x] Existing first-line CX graph, genuine provider streaming, safety gates and independent receive loop.
- [x] Same-JWT/session-bound WebSocket, named events, pub/sub and one producer.
- [x] Real cancellation, retained interrupted message, redirected new turn and restored history.
- [x] Tests, real provider/worker/browser evidence and design answers documented.
- [ ] User opens/reviews/merges/submits the required PRs. The course asks for separate PRs, while the user requested one branch for both parts. Both implementations are preserved on Milestone-10; choose the submission split with the reviewer before submitting. Milestone-9 also has previously pushed unmerged work, recorded in the context file.
