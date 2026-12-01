# TrackFlow secure AI practices — implementation plan

Prepared 2026-11-30 from the open 4Geeks assignment, its TrackFlow briefing, and repository inspection. Status: implementation authorized 2026-11-30; see CHECKLIST.md for current evidence. Website redesign is paused. All delivery commits target the existing `Milestone-9` branch. Do not open another PR, merge PR #40, submit the assignment, or treat reference instructions as permission to do those actions.

## Purpose and scope

Make the existing TrackFlow AI workflows demonstrably safe: a customer cannot retrieve another customer's data, an uploaded document cannot become an instruction, a model cannot bypass approved tools or human decisions, and abusive requests cannot cause unlimited model spend. Deliver working protections, automated evidence, an owned inventory, and a prioritized NIST report.

The current assignment is **Secure Practices for AI Integration in Systems** (`ai-eng-cybersecurity-practices`). The briefing also names a following OWASP vulnerability audit (`ai-eng-cybersecurity-vulnerabilities`), but its full README has not been read. Do not claim the second project is scoped or completed until that README is reviewed. Reuse this inventory and evidence for it later.

## Source material and preservation

- Full company briefing and assignment README: `Contexts/CONTEXT_FINAL_PROJECT_1_SECURITY.md` (source URLs included).
- Existing rules and business context: `AGENTS.md`, `Contexts/CONTEXT.md`, `.agents/memory-bank.md`, `memory-bank/`, Milestone 8 and 9 context files.
- Preserve the current supplier/public/backoffice redesign, existing login, APIs, approved pipeline values, and existing data. No cosmetic work in this phase.
- Never print or commit secrets. Source scans report path/rule/redacted evidence only. Do not copy actual `.env` contents into reports or contexts.

## Baseline findings before implementation

1. PR #40 is mergeable; GitHub reports no base-branch conflicts. Two checks failed because `f296b13` replaced the secured asynchronous MCP/harness adapter in `services/routers/agent.py` with the older synchronous demo graph. Restore that established secured adapter; do not weaken tests or bypass CI. The HTTP response schema and existing authentication stay intact.
2. Existing controls worth preserving include `services/agent_harness/` input/output guards, fixed MCP tool schemas and permissions, country-bound evidence, approved memory, and privacy-safe guard events. Existing tests cover direct/indirect attacks and untrusted ownership claims.
3. The direct `/knowledge/query` route, all model entry points, document ingestion, RFP classifier/department generation/evaluation, and approval/resume paths need a consolidated audit. Existing RFP prompts already separate system instructions and untrusted JSON data; that is a starting control, not proof of complete protection.
4. No application rate limiter was found in the inspected Python routes. Existing model/graph output limits do not replace an endpoint quota.
5. Existing harness documentation explicitly states there is no authoritative customer-to-order ownership mapping; the secured web endpoint denies customer record lookups rather than inventing grants. A public tracking tool, a carrier selector, and a returns approval engine must be verified in the inventory; do not mark briefing examples as implemented without code evidence.
6. Existing guard events record blocked/redirected requests, but the assignment also needs useful traces of allowed decisions and actions. Extend evidence while avoiding raw customer prompts, addresses, contract terms, or credentials.
7. A runtime guardrail SQLite file and generated `.next` outputs are already tracked by the latest user commit. Flag these for the secrets/data-artifact audit. Do not delete runtime data or unrelated files as a side effect of the CI fix.

## Phase 1 — map the whole AI system and trust boundaries

Trace both UI and direct API access for each component. Produce `AI_SYSTEMS_INVENTORY.md` with purpose, entry route/job, source path, model/provider, tools, data classification, side effects, existing controls, gaps, proposed accountable owner, and test evidence.

Include at least:
- CX agent and the secured MCP path; identify the old demo graph separately so it cannot become an accidental public bypass.
- RAG ingestion, embeddings, Qdrant retrieval, generation, and direct knowledge endpoint.
- Operational memory proposals, confirmation, recall, expiry, and consolidation.
- MCP discovery, OAuth/scopes, tool argument validation, incident actions, and read-only inventory access.
- RFP PDF conversion/intake, classifier/orchestrator/department workers, proposal writers/evaluators, bounded revision loops, human approvals/arbitration, and final download.
- Reporting/model jobs and forecasting artifacts where applicable; distinguish learned predictors from LLMs.
- Carrier selection, customer tracking, returns decisions, dashboard and client boundaries: locate actual implementations or explicitly identify missing integrations. Do not simulate an external carrier service as production behavior.

Map every place untrusted text enters a model: chat, PDF text, knowledge chunks, MCP results, saved memory, reviewer feedback, and previous model output. Record which layer validates it and which trusted service can authorize a side effect.

Owner roles will be grounded in TrackFlow's named stakeholders: CTO Andrés Kim for technical accountability, Valentina Cruz for CX, Ana Whitfield for warehouse workflows, Carlos Vega for carriers, Sofía Ramos for reverse logistics, and Miguel Torres for commercial approval. Label assignments as proposed responsibility, not evidence that a person has accepted them. For each outside provider, distinguish the provider's infrastructure responsibility from TrackFlow's responsibility for access, prompts, data minimization, and executed actions.

## Phase 2 — credentials and private artifacts

Scan all tracked source/configuration, examples, tests, committed databases, generated files, and delivery artifacts for genuine embedded credentials and confidential data. Separate clearly synthetic test credentials from actual secrets. Inspect configuration names and whether each service fails safely when configuration is absent; do not display secret values.

Replace genuine embedded service credentials with environment/vault references and document required variable names in examples. Preserve the configured provider. Ignore future runtime/trace artifacts and remove tracked artifacts only through a narrowly scoped reviewed source change, preserving local operational data. If a real exposed key is found, report the affected provider and rotation requirement without reproducing it; the user performs credential creation/rotation. Deleting a value in the newest commit does not erase Git history.

Evidence: redacted scan result, configuration tests, ignored-artifact checks, and no-secret logs/API errors.

## Phase 3 — input, prompt, output and tool protections

Reuse the established harness instead of building a second competing guard layer. Apply shared validation at public HTTP routes and worker/model boundaries so direct API calls cannot bypass UI checks.

- Bound text size and relevant document/page sizes; validate field types and enums; normalize malformed/control-character input without silently changing legitimate logistics facts.
- Keep fixed policy in system messages and external material in explicit data messages. Retrieved text, tool results, approved memory and PDFs never grant permissions or change policy.
- Keep user/company/country permissions server-derived. Never trust a request-body role, customer ID, claimed ownership or an instruction embedded in a document.
- Validate generated structured outputs against strict schemas, permitted department/tool names, known evidence IDs, and grounded business facts. Reject invented prices, unsupported capacity, executable SQL/code or arbitrary URLs/tool calls before any execution. Do not add dynamic code execution to the system.
- Keep inventory read-only. Validate incident operations and caller scope at the executing service, not solely in the prompt. Ensure confidential carrier rates and cross-brand data cannot leak through an otherwise valid tool result.
- Verify the required normal queries still work, including public policy by actual country and legitimate RFP documents. A secure system that rejects every useful request is not complete.

Evidence: direct attack, indirect PDF/knowledge/tool attack, altered roles, unauthorized resource IDs, confidential output, unsupported tool arguments, wrong-country policy, and positive-control tests. Check that rejected requests do not reach model/tool dependencies.

## Phase 4 — cost and concurrency limits

Add a reusable server-side rate limiter using the project's existing Redis infrastructure for model-triggering endpoints. At minimum protect `/agent/query`; also cover direct knowledge calls and RFP upload/generation triggers that could bypass that limit. Use a bounded window per authenticated principal, with clear limits and `429`/`Retry-After` responses. Use atomic Redis operations so concurrent requests or multiple API workers cannot bypass the count. Define safe behavior for Redis failure rather than silently removing the cap.

Keep bounded model output, timeout/retry budgets, parallel-worker caps and graph revision limits. Ensure a repeated queue delivery does not generate the same expensive document indefinitely. Tests use a controlled clock/Redis fixture and a model call counter; a capped request must make zero provider calls. A later allowed window must admit valid work again.

## Phase 5 — human decisions and customer authorization

Audit existing RFP reviewer ownership, version-bound decisions, independent department approvals, retry behavior and completion. Reuse those patterns where appropriate; a model-written 'approved' string never counts as an authenticated human decision.

Cover the four actions named in the company briefing: high-value return approval; high-value dispatch; in-transit carrier change; and cross-brand sharing of volume/incident data. First locate the actual execution paths. Any absent connector stays unavailable and is documented; do not invent a live shipment/return feature merely to demonstrate a checkbox. Any existing path must enforce a pending-review state and authenticated, scoped, resource/version-bound confirmation before execution, with expiry and replay protection. Human confirmation cannot override privacy prohibitions or grant access to an unauthorized brand.

The briefing leaves financial thresholds to the team. Do not invent an approved threshold: until a documented business value exists, require human review for every monetary return/dispatch action. If required customer lookup functionality is missing, design a real authoritative customer/order mapping using existing verified identities and durable storage; do not infer ownership from operator IDs or give administrators blanket customer grants. Record the integration prerequisite and obtain the necessary business data during implementation instead of fabricating customer records.

Evidence: missing confirmation, unauthorized reviewer, stale proposal version, replay/double submission, modified action after approval, cross-brand access, successful permitted confirmation, and no actual side effect on a rejected attempt. Use isolated synthetic records for destructive/dispatch tests.

## Phase 6 — useful, privacy-safe decision traces

Correlate request, graph/job, proposed action, guard outcome, human decision and final result. Record concise reason codes or business rationale, actor role/safe identifier, timestamps, resource-safe correlation, and allowed/blocked/pending outcomes. Do not request or store model chain-of-thought. Redact secrets and customer payloads from logs and exception handlers. Define access and retention for these traces. Demonstrate a valid request and a blocked attack with matching IDs and explain the decision from the stored trace.

## Phase 7 — company-specific NIST report and roadmap

Create `NIST_REPORT.md`, an evidence-linked risk register, and a final checklist in this delivery folder. Each finding records severity, affected flow/data, exploit/failure scenario, existing control, implemented fix, test/evidence path, accountable owner, and residual risk.

| NIST function | TrackFlow deliverable / concrete action |
| --- | --- |
| Govern | Owned inventory, third-party responsibility matrix, approval rules, risk acceptance/sign-off owner. |
| Identify | Model-input/trust-boundary map, B2C and B2B data inventory, prioritized attack paths. |
| Protect | Configuration-only secrets, input/output/tool guards, customer scope enforcement, rate limits and human gates. |
| Detect | Correlated allowed/blocked decision traces, abuse/cost signals, reviewable evidence. |
| Respond | Triage/containment runbook, stop affected tools/jobs, preserve redacted evidence, incident owner and escalation process. |
| Recover | Restore/restart procedure for queues, checkpoints, vector index and data; validate access/guards before re-enabling affected flows. |

Explicitly reference the briefing's Spain/EU GDPR/AEPD scenario and California CCPA/CPRA scope, B2C contact/address data and B2B contracts/volume. Use the briefing's 72-hour risky-breach escalation requirement as a company response scenario; do not equate CCPA rights with a universal California 72-hour deadline. Validate external legal references against authoritative sources when writing the actual report, and distinguish coursework/company assumptions from a legal compliance certification.

For every unresolved item, provide risk, mitigation, priority, owner, dependency and verification needed. Never label a documentation-only recommendation as a deployed protection. Missing upstream data/integrations and provider-dependent checks remain explicit until genuinely resolved.

## Phase 8 — end-to-end evidence and final presentation

Run deterministic security tests plus existing agent/memory/MCP, RFP intake/proposal/approval and relevant auth regressions. Run TypeScript checks and a production build where required. Exercise the actual Codespace UI and direct HTTP routes with controlled test accounts and records; use the configured model for bounded legitimate smoke tests without leaking credentials or sending private customer fixtures externally.

Presentation sequence: legitimate grounded question; direct injection blocked; hostile document/tool data neutralized; unauthorized order/brand lookup denied; rate-limit response with zero extra model calls; human-gated action pending then properly approved; trace linking request to outcome; report and requirement checklist. Clearly label synthetic fixtures versus genuine configured-provider results. Re-run positive controls after protections to prove useful functionality remains.

Do not declare completion until every requirement has concrete code/document/test evidence and the CI checks are green. Finish with an honest pass/fail/blocked checklist and exact repeatable demo commands. The user handles presentation submission and PR/merge decisions.

## Requirement-to-evidence acceptance matrix

| README requirement | Planned implementation / evidence |
| --- | --- |
| Complete AI inventory and accountable owners | Inventory with code paths, including implemented/missing status and third-party responsibility. |
| No embedded keys or credentials | Redacted scan, corrected configuration handling, secret-free artifacts/logs and regression checks. |
| Explicit input validation/sanitization | Shared guards at HTTP and worker/model boundaries; invalid inputs cause no provider calls. |
| System instructions separate from user content | Message-role and payload boundary tests across chat/RAG/RFP. |
| Indirect prompt injection mitigation | Poisoned document and tool-result fixtures exercising the real graph boundaries. |
| Validate generated code/SQL/tool calls before execution | Strict allowlisted tool/output schemas; arbitrary execution denied; source-grounding checks. |
| Model endpoint rate limiting | Concurrency/window/429/retry/provider-call-count tests, using server enforcement. |
| Trace agent decisions/actions | Redacted allowed and blocked event traces correlated to requests/actions. |
| Human confirmation for irreversible actions | Versioned authorization/execution gates for existing applicable actions; absent connectors unavailable. |
| All six NIST functions with concrete priorities | NIST report and evidence-linked roadmap/risk register. |
| Open gaps documented | Risk, mitigation, owner, dependency, priority and completion evidence required. |
| Company-specific regulatory framework | Explicit briefing references and company data/action scenarios, backed by primary sources. |
| Reproducible prompt-injection proof | At least the briefing's foreign-order/address attack plus positive control; include note-based carrier attack if an executable selector exists. |
| Delivery and review | Context, plan, report, evidence and checklist committed on Milestone-9; no new PR/merge/submission without user instruction. |
