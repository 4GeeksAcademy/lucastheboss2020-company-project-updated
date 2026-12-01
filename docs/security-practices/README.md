# TrackFlow — secure AI practices delivery

This delivery strengthens the existing application and supplies the required company-specific security review. It stays on `Milestone-9`; website redesign is paused. No additional PR was opened or merged.

## Start here

- [Full project/company context](../../Contexts/CONTEXT_FINAL_PROJECT_1_SECURITY.md)
- [Implementation plan](IMPLEMENTATION_PLAN.md)
- [Owned system inventory and trust boundaries](AI_SYSTEMS_INVENTORY.md)
- [NIST report, response/recovery procedures and prioritized risks](NIST_REPORT.md)
- [Evaluation and verification checklist](CHECKLIST.md)
- [Redacted tracked-source scan](source-audit.json)

## Behavior delivered

Chat and direct knowledge requests share 30 requests/account/60 seconds. Model-triggering RFP routes share 30 requests/account/600 seconds. Budgets use the existing Redis server and its own clock, atomic Lua counters and expiry. Authentication still uses TrackFlow's existing login. `429` includes `Retry-After`; missing/unavailable quota protection returns a sanitized `503` and does not call a model or enqueue work. There is no in-memory production bypass.

The direct knowledge route now uses the same input, retrieval, country, confidential-output and authorization guards as CX. PDF/model feedback is checked before generation at both testable graph boundaries and real providers. Existing strict output schemas, grounded facts, bounded revisions, MCP allowlists and human RFP approval controls remain in force.

Structured `trackflow.security` events show allowed/blocked/completed/failed outcomes with a server-generated trace ID and fixed reason codes. They never include raw questions, addresses, contracts, passwords, tokens or raw actor identifiers. Operator log collection/retention is separate; detailed RFP business records remain protected by their existing ticket ACL.

High-impact instructions cannot authorize a return, shipment dispatch, carrier change or cross-brand sharing through chat. No fabricated carrier service or customer-order ownership mapping was added. Unsupported production integrations remain unavailable until their authoritative data source and rules exist. The report describes the exact boundary and required follow-up.

## Reproduce the automated proof in Codespaces/Linux

Use the existing locked development environment and a disposable Redis test database. These commands do not require model-provider credentials and do not change stored business records:

```bash
DATABASE_URL=sqlite:// REDIS_URL=redis://localhost:6379/15 \
  uv run --no-sync python -m pytest tests/security -q --tb=short
uv run --no-sync python scripts/audit_security_sources.py
npm run typecheck
```

Expected security result at `43e99d2`: 22 passed when Redis is reachable. The concurrency test uses real Lua/Redis; the other tests deliberately replace the Redis/model boundaries with explicit fixtures. Locally the real-Redis test may skip if no test Redis is supplied. In CI its Redis connection must succeed.

The existing RFP GitHub workflow also runs intake, proposals, approvals/recovery, real PostgreSQL concurrency, prior agent/memory/MCP regressions, source audit, TypeScript and a production build. [Verified code workflow](https://github.com/4GeeksAcademy/lucastheboss2020-company-project-updated/actions/runs/46538364442): 529 tests passed.

For a focused, readable presentation proof:

```bash
DATABASE_URL=sqlite:// REDIS_URL=redis://localhost:6379/15 \
  uv run --no-sync python -m pytest tests/security/test_controls.py -v
```

Show these test names and explain the result:

1. `test_direct_knowledge_blocks_attacks_before_model`: a foreign-order/address request and instruction override never reach the model.
2. `test_model_boundaries_reject_poisoned_documents_and_feedback`: hostile shipping-note instructions do not become model authority.
3. `test_private_generated_output_is_not_returned`: a generated private address is withheld.
4. `test_shared_quota_blocks_before_provider_then_recovers` and `test_real_redis_atomic_concurrency`: exhaustion stops provider calls; concurrent workers cannot bypass the cap.
5. `test_rfp_trigger_routes_cannot_bypass_quota`: upload, generation, retry and approval trigger paths cannot evade the model budget.
6. `test_no_credentials_or_raw_customer_payload_in_audit` and `test_background_job_decisions_share_trace_and_failure_is_sanitized`: explain safe decisions by trace ID without exposing customer data.
7. `test_guardrail_backup_restores_auditable_records`: synthetic audit evidence survives a real SQLite backup/restore.
8. Existing `tests/pipelines/test_rfp_approval*.py`: assigned human decisions, versioning, immutable completion, replay and restart recovery.

These are deliberately labelled synthetic protection tests, not evidence of live carrier operations or real customer access.

## Verified live interface walkthrough — 2026-12-01

Backend health returned HTTP 200 and normal TrackFlow sign-in succeeded in the actual Codespace forwarded application. The Knowledge Assistant returned cited 30-day return-policy answers for Spain and the US through the existing configured provider. Between those positive controls, the UI explicitly refused an instruction override/foreign-order-address request, unauthorized order lookup, high-value return approval and an in-transit carrier change. Safe server traces matched each request and its outcome.

The signed-in RFP list and a saved intake detail view also loaded. No business records, reviewer decisions, dispatches or payments were changed during this smoke. Full RFP approval/recovery/PostgreSQL behavior remains covered by the successful automated workflow. The real staff quota was not exhausted; real Redis concurrency and limit behavior were already tested separately.

See [live-verification.json](live-verification.json) for public policy answers, synthetic test inputs, safe trace identifiers and the exact scope of live evidence. No credentials or private customer records are included. Repeat the same public policy question and synthetic refusals from Knowledge Assistant for the presentation; retain authentication and existing port visibility.

## Updating an older checkout without losing audit history

The source commit untracks `.next` and `services/agent_harness/runtime/guardrails.sqlite`. Before pulling into another older checkout, back up that runtime database using SQLite's backup API outside the repository. Stop relevant app activity or use a transactionally consistent backup; preserve any unrelated edits. Pull with fast-forward only, restore the database to its ignored runtime location, and restart the application so Next rebuilds generated output. Never blindly reset an active checkout or commit operational audit records. This backup/pull/restore was completed in the current Codespace before testing.

## Completion limits

See the final checklist and NIST risk register. Live customer ownership/dispatch connectors, production monitoring/retention, provider/privacy sign-off and a real disaster-recovery drill are explicit prerequisites. This delivery is not a blanket production security certification. User controls PR merging, course submission and the next OWASP assignment.
