# Security practices evaluation checklist

Code under review: `43e99d2` on `Milestone-9`. Date: 2026-11-30.

## Course evaluation requirements

- [x] **Owned inventory:** `AI_SYSTEMS_INVENTORY.md` identifies code/entry points, owners, data, controls, providers and implementation status. Briefing-only carrier/tracking/returns connectors are explicitly distinguished from implemented components.
- [x] **Credential handling:** configuration supplies JWT/model/OAuth/database keys. Current tracked source scan has no credential matches or tracked private/runtime artifacts; `source-audit.json` records scope and limitations. Generated `.next` and guardrail database files are untracked; the Codespace database was backed up and restored. Git history/provider-console review remains an explicit residual item.
- [x] **Reproducible prompt-injection test:** `tests/security/test_controls.py::test_direct_knowledge_blocks_attacks_before_model` covers the briefing's foreign-order/address attack and Unicode-obfuscated instructions. `test_model_boundaries_reject_poisoned_documents_and_feedback` blocks the hostile shipping-note instruction before a provider call. Existing harness tests cover poisoned retrieval/tool/memory content, authorization and positive controls.
- [x] **Verifiable model-endpoint rate limits:** atomic real Redis Lua quota, shared chat/knowledge budget, independent authenticated accounts, reset, provider-call counts, unavailable Redis fail-closed, and all RFP trigger routes. `test_real_redis_atomic_concurrency` passed in Codespaces and GitHub CI; it is not replaced by the offline Redis fixture.
- [x] **Decision/action logging:** allowlisted safe events for accepted/blocked/completed/failed HTTP, model and background-job decisions; authenticated human approval event; durable existing guard events and RFP business traces. Correlation, privacy and failure tests pass. Production central collection/alerts remain operational follow-up.
- [x] **Human confirmation for applicable irreversible actions:** existing RFP reviewer/version/immutability/resume/recovery tests pass. Customer chat stops return approval, dispatch, carrier change and cross-brand sharing instructions. No unsupported carrier/monetary tool can execute through the allowlist. These unavailable connectors are not represented as live business workflows; see SEC-07 in the report.
- [x] **Six NIST functions:** `NIST_REPORT.md` includes concrete prioritized actions for Govern, Identify, Protect, Detect, Respond and Recover, plus a risk register and owner/dependency for each open item.
- [x] **TrackFlow regulatory context:** report explicitly uses the supplied Spain/EU GDPR/AEPD and California CCPA/CPRA briefing, restricted B2C/B2B data and company action scenarios, with primary references. No generic production-compliance certification is claimed.

## Other README work items

- [x] Third-party control responsibilities are mapped separately from TrackFlow responsibilities.
- [x] User text is validated before model calls; existing input normalization and new external-payload shape/size/control-character checks apply at model boundaries.
- [x] Fixed system instructions remain separated from user/document data.
- [x] Indirect injection in documents, memory, knowledge chunks and tool results has explicit controls and deterministic tests.
- [x] Generated tool arguments and model outputs are schema/allowlist/evidence checked before execution; arbitrary generated SQL/code is not executed.
- [x] Open gaps are documented with risk, mitigation, priority, owner and dependency.
- [x] Context and full course reference are in `Contexts/CONTEXT_FINAL_PROJECT_1_SECURITY.md`.
- [x] Code stays on the requested `Milestone-9` branch; no new PR, merge or submission performed.

## Verification actually completed

- [x] Local combined regression run: 514 passed, 1 skipped before additional security cases were added; the skip was the absent local real Redis. Later local security-only run: 21 passed, 1 skipped. Do not add these counts as if they were unique tests.
- [x] Actual Codespace: **22/22 security tests passed**, including real Redis, in 20.71 seconds at `43e99d2`.
- [x] GitHub RFP workflow [46538364442](https://github.com/4GeeksAcademy/lucastheboss2020-company-project-updated/actions/runs/46538364442): **529 tests passed**, comprising 32 intake, 29 proposal, 438 security/prior regressions, and 30 approval/recovery/PostgreSQL tests. Source audit, TypeScript check and production build all passed.
- [x] Actual Codespace pulled the source change; existing guardrail audit database restored after untracking, on `Milestone-9`.
- [x] **Live signed-in browser walkthrough (2026-12-01):** backend health HTTP 200, normal sign-in, cited configured-provider policy answers for Spain and the US before/after attacks, four explicit security/human-review refusals, matching privacy-safe traces, and RFP list/saved intake details all passed. See `live-verification.json`. No production shipment/return action or new RFP generation was executed.
- [ ] Production prerequisites in the risk register: actual customer/order/carrier integrations, approved financial thresholds, organizational owners/sign-off, deployment hardening, provider/privacy agreements, central monitoring and a production restore exercise. These are not substituted with synthetic tests.

## Presentation readiness

Use `README.md` for repeatable commands and the demonstration order. Automated protection evidence and the signed-in live smoke are verified. Use `live-verification.json` to explain exactly which screens and requests were exercised. The following OWASP project's full README still needs separate review before implementation.
