# TrackFlow — NIST CSF 2.0 security review

Review date: 2026-11-30. Scope: the current TrackFlow monorepo implementation on `Milestone-9`, including CX, RAG, memory, OAuth MCP tools, RFP intake/generation/approval and related data surfaces. This is a technical coursework security review, not a production compliance certification or a substitute for counsel's applicability assessment.

## Company and regulatory context

The source company briefing is copied verbatim in `Contexts/CONTEXT_FINAL_PROJECT_1_SECURITY.md`. TrackFlow operates between Los Angeles and Zaragoza. B2C recipient contacts, addresses and order records are restricted; B2B contract/volume/incident data and negotiated carrier rates are confidential. Customer chat must not expose carrier credentials or another customer's records.

For Spain/EU, the briefing specifies GDPR and the AEPD. The response procedure evaluates whether a personal-data breach requires supervisory notification; where required it must be without undue delay and, where feasible, within 72 hours after awareness. This does not mean every incident must be reported or every affected person has the same deadline. See [AEPD notification guidance](https://www.aepd.es/derechos-y-deberes/cumple-tus-deberes/medidas-de-cumplimiento/brechas-de-datos-personales-notificacion) and [European Commission obligations](https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/obligations_en).

For California, the briefing specifies CCPA/CPRA. TrackFlow must evaluate applicable access/deletion/opt-out obligations for B2C data and protect confidential B2B records. California breach notification is a separate legal assessment; do not transplant GDPR's 72-hour rule to it. Refer to the [California Attorney General CCPA guidance](https://www.oag.ca.gov/privacy/ccpa) and [breach reporting guidance](https://www.oag.ca.gov/privacy/databreach/report-a-breach). Business applicability, exemptions, notifications and international transfers need the accountable privacy/legal owner's sign-off.

The report follows the six [NIST CSF functions](https://csrc.nist.gov/glossary/term/csf_function). Priorities below are implementation decisions for this company, not a claim of a NIST assessment score.

## Govern — accountability and third parties

**Concrete action (P1):** publish the complete component inventory, trust-boundary map and provider responsibility matrix in `AI_SYSTEMS_INVENTORY.md`. Proposed owners are Andrés Kim (technical), Valentina Cruz (CX), Ana Whitfield (warehouse), Carlos Vega (carrier), Sofía Ramos (returns), Miguel Torres (commercial), and Thomas (executive). These are proposed assignments requiring organizational acceptance.

The model provider cannot authorize a customer's order, interpret a PDF as company policy, or confirm a business action. TrackFlow owns endpoint validation, minimum necessary data, identity-to-resource authorization, tool execution and review gates. Logto issues identity tokens; TrackFlow still verifies issuer/audience/scope and resolves ownership. Hosting/database providers do not replace TrackFlow access or retention policies.

**Residual / owner:** Andrés and compliance must sign off provider retention/region/processing agreements and propose a formal risk owner for each open item. No new credentials or provider permissions were created during this implementation.

## Identify — inventory and high-value data paths

**Concrete action (P1):** enumerate every model ingress: user questions, PDF extracts, retrieved policy text, tool arguments/results, recalled memory, previous drafts and reviewer feedback. Map each to actual code and validation boundaries in the inventory.

The latest baseline commit had exposed the older demonstration graph through `/agent/query`, bypassing the secured adapter. The adapter was restored and the existing regression tests passed. This is a production-relevant regression class: a working page is not evidence that its agent path is secured.

Current repository limitations are explicit: there is no authoritative B2C/B2B-to-order connector, dedicated live shipment tracking tool, executed carrier-selection/dispatch integration or monetary returns engine in this fork. A briefing example is not evidence of deployed functionality. Customer-record requests fail closed; no admin or request-body role creates a customer grant.

**Residual / owner:** Andrés, Valentina, Carlos and Sofía must supply authoritative systems/data before those operations can become available. Do not substitute fabricated customer ownership or incident status for shipment delivery status.

## Protect — implemented preventive controls

**Concrete action (P0):** close API/model bypasses and enforce shared request budgets.

1. `/agent/query` keeps the secured MCP/harness graph, existing authentication and response shape. Input normalization, domain, instruction-change, confidential output, country and resource ownership guards remain in force.
2. `/knowledge/query` now uses the same harness and guarded retrieval/generation boundary. Its direct API route cannot bypass the agent's injection, customer reference, country or output checks.
3. Both routes share **30 requests per authenticated account per 60-second fixed window**. RFP upload/intake retries/proposal retries and model-triggering approval routes share **30 requests per account per 600-second fixed window**. Read-only list/poll/download routes and reviewer assignment do not consume that quota.
4. Redis owns time, count and expiry in one Lua operation. No in-memory production fallback exists. Exhaustion returns `429` with `Retry-After`; unavailable protection returns sanitized `503` before any model or queue dispatch. Fixed windows allow a boundary burst of up to two windows' budgets; the deployment-wide spend ceiling remains a separate control.
5. RFP input is checked at both fixture-testable async boundaries (`call`/`ask`) and real provider methods. Oversized, malformed-control, instruction-injection and secret-bearing payloads are rejected before generation. Fixed system/user roles, strict schemas, known evidence IDs, numerical grounding and departmental constraints remain. Intake provider calls now have an explicit 60-second timeout and no provider retry; existing graph/token/revision caps remain.
6. MCP operations are fixed/allowlisted, have strict typed arguments and are reauthorized before execution. Inventory stays read-only. No model-generated code or SQL is executed.
7. High-impact return/refund approval, dispatch, carrier changes and cross-brand sharing requests are explicitly stopped at chat input. This chat handoff is not a production dispatch approval system. Existing RFP approvals are real, authenticated, assigned-reviewer and version-bound; approvals cannot be supplied by model output, replayed against a changed version, or mutate an already-final document.
8. Current tracked source was scanned for known provider/private-key/credential-URL patterns and Python credential literals with redacted output. No matches were found. `.next` and the guardrail runtime database are removed from Git tracking, with local operational files preserved and ignored. No `.env` credential file is tracked. `source-audit.json` describes exact scope/limitations; this is not a history-wide secret audit.

**Evidence:** `tests/security/test_controls.py`, `tests/agent_harness/`, `tests/agent_memory/`, `tests/mcps/`, RFP pipeline/API/recovery suites, and the CI source-audit step.

**Residual / owner:** adversarial text filters cannot prove immunity to all obfuscation or malicious semantics. Maintain authorization/tool limits even when textual detection misses an attack. Redis is a required availability dependency. Financial thresholds were not invented; unsupported monetary actions remain unavailable for chat execution.

## Detect — visible decisions without confidential logs

**Concrete action (P1):** emit allowlisted JSON security events to the process stream using `trackflow.security`. Fields are server-generated request ID, operation, outcome and static reason, plus a fixed event name. Formatter supplies event time. There is no prompt, address, contract, token, raw user ID or provider exception payload.

The same request ID follows authenticated HTTP budget acceptance, guard outcomes and completion/failure. For the agent it matches the response's `run_id`; existing durable guard events use that correlation too. A background RFP job receives its own trace shared by its parallel workers. Model schema validation and actual authenticated human decisions emit distinct events. Detailed RFP business traces remain ticket-scoped database records rather than public application logs.

**Evidence:** tests assert shared correlation, positive/negative outcomes, sanitization and context cleanup. Existing guard events retain at most 100,000 events/90 days. Security stream collection/retention is an operator task; no claim of an installed centralized SIEM or alert service is made.

**Residual / owner:** Andrés must configure restricted log collection, rotation and retention, alerts for quota/protection failures and repeated blocks, and retention/deletion of RFP uploads and detailed business traces before production.

## Respond — containment and escalation

**Concrete action (P1):** use this procedure when evidence suggests data leakage, unauthorized action or repeated prompt injection.

1. Record first awareness time (UTC), request/run IDs and affected subsystem. Do not paste raw payloads, credentials or customer addresses into ordinary issue trackers.
2. Andrés owns technical triage; Valentina/Carlos/Ana/Sofía/Miguel assess operational impact. Escalate suspected personal-data exposure immediately to the appointed privacy/legal decision maker and Thomas. These are proposed operating responsibilities, not an already staffed on-call rotation.
3. Stop the affected worker/connector or withdraw its public route through approved deployment controls. Preserve authentication and audit evidence. Never disable guards, quotas, TLS or authorization to restore throughput.
4. Determine affected principals/brands, record categories, unauthorized side effects and ongoing access. Keep unrelated customers' records isolated. Rotate compromised credentials through their provider console with the credential owner; no secret is included in evidence.
5. Evaluate GDPR/AEPD notification from awareness, including the 72-hour timing where applicable. Evaluate California notification and privacy rights separately with counsel. Keep a decision log even when notification is not required.
6. Fix the exploit and add the exact failing scenario as a deterministic regression. Require responsible human sign-off before the affected capability resumes.

**Residual / owner:** privacy contacts, escalation coverage and external notification execution need organizational sign-off. This project does not send legal notices or rotate keys on the user's behalf.

## Recover — restore safely and verify useful behavior

**Concrete action (P1):** preserve durable approvals/memory/guard evidence; restore only into an isolated environment first.

1. Before updating an older Codespace checkout, back up its guardrail SQLite using SQLite's backup API. Untracking a file in Git must not erase operational history when another checkout pulls the change. Preserve generated local changes separately; do not apply old generated output over new source.
2. Use the existing database backup process for PostgreSQL/Supabase business records/checkpoints; validate recovery into a test database with restricted access. Confirm queue state, pending human decisions and immutable final documents before restarting workers. Do not auto-approve pending work.
3. Rebuild the Qdrant policy index from approved documents; do not use it as the authoritative customer/order database. Restore memory and TTL/approval metadata together.
4. Run guard backup/restore test, approval crash/replay/recovery tests and protected route smoke checks. Verify a legitimate policy question, blocked injection, quota rejection/recovery and unauthorized lookup denial. Check all three RFP stages still work without duplicate actions.
5. Andrés authorizes restart with the affected business owner after tests pass; monitor restricted security events. Record restore duration, data-loss window and unresolved conditions.

**Evidence:** a synthetic SQLite backup is restored and its durable guard event verified; existing approval recovery tests exercise business-commit/checkpoint crash windows and safe resumption. Actual production database backup restoration and a measured RTO/RPO drill are not proven by those tests.

## Risk register and improvement roadmap

| ID / priority | Finding / risk | Delivered mitigation | Residual action / proposed owner |
| --- | --- | --- | --- |
| SEC-01 P0 fixed | Old demo adapter bypassed secured agent path | Restore secured async adapter; existing tests + direct-route shared-guard tests | Keep regression gate mandatory; Andrés. |
| SEC-02 P0 fixed | Direct knowledge route bypassed CX guards | Shared input, external retrieval and output/country checks | Refresh attack corpus and policy sources; Valentina/Andrés. |
| SEC-03 P1 fixed | Unbounded repeated model-trigger requests | Shared Redis quotas, real concurrent Lua test, 429/503 before work | Deployment-wide provider spend ceiling, account-abuse protections and monitoring; Andrés. |
| SEC-04 P1 fixed | PDF/feedback injection could reach model relying on prompt alone | Reject hostile external payloads at real and fixture boundaries; strict existing schemas | Broader semantic attacks remain possible; retain least-privilege tools and human gates; Andrés/Miguel. |
| SEC-05 P1 fixed | Normal/failed decisions not consistently visible | Structured safe request/job/model/human events | Restricted centralized collection and alerting; Andrés. |
| SEC-06 P1 fixed for current branch | Generated build/runtime records committed | Untrack generated build + guard database, ignore runtime, CI source audit | Git history and provider-console review not performed; maintain backups and assess historical exposure; Andrés. |
| SEC-07 P0 prerequisite | No authoritative order/brand mapping or live carrier/returns connector | Fail closed; no fabricated grants; unsupported high-impact actions blocked | Authoritative connector, per-resource ACL and business-approved thresholds before enabling; Valentina/Carlos/Sofía/Andrés. |
| SEC-08 P1 open | Detailed RFP uploads/traces and logging retention need production policy | Existing ticket ACL, no raw customer data in new security logs | Define retention, deletion/legal holds, backup retention and test it; Miguel/Andrés/privacy owner. |
| SEC-09 P1 open | Provider/legal/hosting configuration not audited as a production deployment | Environment-only credential handling and restricted test evidence | Verify contracts, transfer/region settings, least privilege, TLS/network access and real restore drill; Andrés/compliance. |
| SEC-10 P2 open | No organization-wide on-call/notification exercise | Concrete response/recovery procedures and proposed roles | Assign real privacy contacts, rehearse incident + restore, establish RTO/RPO; Thomas/Andrés. |

## Completion boundary

The assignment's implementation, inventory/report and reproducible protection evidence are delivered for components present in this fork. Open production prerequisites remain explicit above. No carrier action, production privacy certification, organization-wide monitoring, real customer lookup or production disaster-recovery drill is represented as implemented without evidence. The following OWASP project and deployment hardening remain separate scope.
