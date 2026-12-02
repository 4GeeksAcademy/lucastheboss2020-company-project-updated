# TrackFlow — Web Vulnerability Audit and Remediation

Prepared 2026-12-01 from the full open 4Geeks README, TrackFlow briefing and read-only source inspection. **Implementation approved and delivered; see README, verification and CHECKLIST for current evidence.** Keep the existing `Milestone-9` branch; no new branch, PR, merge or submission. Website redesign remains paused.

## What this project adds

Project 1 delivered AI safeguards and the NIST report. This second project requires effective server hardening, a separate web/frontend/backend/agent audit, remediation of every confirmed critical issue, and reproducible before/after evidence. Prior passing tests are baseline evidence, not a substitute for this audit.

Full reference text is saved in `Contexts/CONTEXT_FINAL_PROJECT_2_OWASP.md`. Reuse the existing inventory and evidence in `docs/security-practices/`, including the live verification closed at `b769efe`.

The company briefing's A02 Cryptographic Failures and A05 Security Misconfiguration correspond to **OWASP Top 10:2021**. Use that labelled edition for the primary course assessment and include a labelled 2025 crosswalk/supplement. Do not mix edition numbers or substitute the separate LLM Top 10 for the ten web categories.

Primary references: [2021 list](https://top10.owasp.org/2021/), [2025 list](https://top10.owasp.org/2025/).

## 1. Establish scope and preserve a baseline

Inventory actual routes, services, workers, stores, ports and deployment paths. Include login/profile/reset, public site/leads, backoffice, inventory, incidents, reporting/telemetry/tasks, RFP upload/generation/review/download, knowledge/RAG, memory and OAuth MCP. Include tracking/client portals, carrier/returns engines and SSE where implementations exist. Identify absent briefing-only integrations explicitly.

Capture the effective operational user/UID, root/sudo usage, SSH settings if present, listening addresses/ports, forwarded-port visibility, container users, file permissions, proxy/header behavior, dependency locks and current tests/build. Inspect configuration names and permissions without exposing values. Preserve existing edits and business data.

Save dated, redacted results under `evidence/before/`. Each finding records component, category, endpoint/file/line, actor, fixture setup, severity rationale, impact, reproduction, actual result and proposed remediation. Suspicious settings are candidates until runtime/data-flow evidence establishes exploitability.

## 2. Establish an auditable hardening target

Distinguish the Codespace container, application containers, forwarded/published ports and GitHub-managed host. A non-root shell does not prove that SSH root login is disabled. Localhost port binding does not prove that an effective firewall exists.

Planned controls and proof:

- Use an appropriate dedicated non-root operational identity. Run hardened application containers under explicit unprivileged UIDs/GIDs. Give only necessary directories write access.
- Separate code, logs, configuration, uploads and persistent data. Restrict secret configuration to the service/administrator; avoid broad recursive ownership changes over the workspace.
- For an SSH service actually in scope, preserve configuration, validate it before reload and prove a working non-root administrative path before disabling root access. Verify effective `PermitRootLogin no` and rejected root connection.
- Define public HTTPS application ingress and restricted operational SSH where needed. Keep Redis, Qdrant, databases, Flower and worker controls internal. Inspect firewall rules, Docker publication, IPv6 and Codespaces forwarding together.
- Keep a hardened runtime configuration separate from development settings, with verification and rollback steps. Preserve legitimate service-to-service traffic.

**Infrastructure dependency:** GitHub-managed host SSH/firewall settings may not be accessible. Do not label those controls passed from a sample configuration or container-only test. Prepare a reproducible Linux hardening target and identify any real Linux server/VM access needed for the course's host-level evidence. Do not create paid infrastructure or expand public exposure as an implied part of this plan.

## 3. Build the complete assessment matrix

Produce **30 primary assessments: ten categories × frontend, backend and agent**. Each cell contains applicability, finding/control result, actual evidence, test, severity and remediation. A category can apply without a vulnerability being found. Untested is not equivalent to not applicable.

| 2021 category | TrackFlow checks |
| --- | --- |
| A01 Access control | Anonymous/expired tokens; creator/reviewer/resource ownership; alternate methods; list/detail/download routes; B2B isolation; MCP tool scopes. |
| A02 Cryptography | Password hashing/reset tokens; TLS/proxy trust; secret configuration; log/build/storage exposure; carrier/client confidentiality. |
| A03 Injection | Parameterized queries, command arguments, HTML rendering, upload paths, model/tool injection; inert payloads in isolated fixtures. |
| A04 Design | Human decisions, versioning/replay, costly-job abuse, quotas, cross-brand sharing and high-impact business rules. |
| A05 Misconfiguration | CORS, security headers/CSP, debug/reload, API docs, default users, container permissions/networks, ports and operational tools. |
| A06 Components | Installed JavaScript/Python versions, reachable advisories, lockfiles, runtime/base images and compatible updates. |
| A07 Authentication | Login abuse, inactive accounts, token expiry/validation, registration privileges, reset expiry/single-use, browser token handling/logout. |
| A08 Integrity | CI/dependency integrity, conversion limits, job/serialization inputs, trusted policy sources, approval/checkpoint/model-output tampering. |
| A09 Logging | Auth/ACL failures, correlated guard/action results, redaction/log injection, restricted log access and operator signals. |
| A10 SSRF | Any user/model-controlled URL, proxy/tool destination, redirect, internal-address access, ingestion or conversion fetch. |

Prioritize TrackFlow's foreign-order/address access, cross-brand volume/incident access, carrier/webhook credentials, and agent permissions for returns/dispatch/carrier changes. Do not fabricate live integrations or ownership grants to demonstrate a checkbox.

The supplementary 2025 mapping explicitly includes supply-chain and exceptional-condition handling (fail-open checks, partial writes, unsafe retries), while retaining the primary course-aligned 2021 assessment.

## 4. Investigate actual findings and prioritize

Read-only inspection has identified these targets, **not confirmed critical findings**:

- `services/Dockerfile` and `uis/Dockerfile` do not declare runtime `USER`; API startup includes `--reload`. Verify effective identities and separate development from hardened deployment.
- `backend/main.py` combines wildcard CORS origins with credentials. Test actual preflight/browser/authentication impact before classifying severity; design an explicit compatible origin policy if remediation is needed.
- `next.config.mjs` forwards API requests. Verify backend authorization and proxy trust/headers; a rewrite alone neither grants authorization nor proves SSRF.
- Redis/Qdrant/Flower have local development bindings; the Codespaces overlay uses host networking and enables Flower's unauthenticated API. Check actual visibility/reachability before calling services public.
- Dependencies, authentication and non-model API permissions require their own assessment despite previous AI tests.

Assign severity from exploitability and business impact. Fix every confirmed critical vulnerability before completion. The README asks for two critical-fix examples: target that evidence where genuine findings support it. If fewer genuine critical issues exist, report honestly and obtain course clarification rather than inflate severity, invent vulnerabilities or present old fixes as newly discovered.

## 5. Remediate with before/after proof

For each critical finding, reproduce the failure with controlled accounts/data, retain the failing result, implement the focused fix, and rerun the same case plus a legitimate positive control. Link evidence to the finding ID and commit.

Likely remediation areas depend on findings: ownership/scope checks, origin/header policies, non-root runtime and directory permissions, internal-only services, restricted operational tools, destination allowlists, safe parsing/command arguments, uncovered auth/job abuse limits and compatible dependency updates. Reuse the existing guards/quota/audit modules.

Use synthetic records, disposable databases and scoped tests. No destructive or third-party scanning, real dispatch/payment actions, credential disclosure or collection of unrelated customer records. Scanner output requires manual confirmation.

## 6. Verify effective controls and useful functionality

Run actual SSH/user/permission/port/firewall checks against the agreed target. Demonstrate denied traffic and permitted application/internal traffic from appropriate network locations. Validate syntax and rollback before reloading access/network controls.

Run dependency/static scans and passive web checks; perform controlled active tests in an isolated environment when justified. Retest every critical fix. Run existing auth/API/agent/memory/MCP/RFP suites, new OWASP regressions, TypeScript and appropriate production/container builds. Keep CI independent of paid model calls and add a bounded configured-provider smoke.

Verify the actual signed-in interface and direct APIs: login, protected data, grounded answers/refusals, and affected RFP/business workflows. No unnecessary modifications to real records. A green scanner alone is insufficient.

## 7. Delivery and presentation

Planned files under `docs/owasp-audit/`:

- `README.md`: scope, tested target, commands and demo sequence.
- `BASELINE.md`: before state and architecture/trust boundaries.
- `OWASP_REPORT.md`: all 30 assessments and separate agent findings.
- `SERVER_HARDENING.md`: applied/effective controls, proof, rollback and managed-platform limitations.
- `FINDINGS.md`: severity, before/after evidence, fixed/open status and remaining owners/risks.
- `CHECKLIST.md`: all 15 course work/evaluation items mapped to honest pass/fail/blocked evidence.
- `evidence/before/`, `evidence/after/`, `verification.json`: sanitized outputs with commit/environment/tool metadata.
- Focused regression tests and hardened configuration/scripts justified by the audit.

Presentation: deployment boundary; non-root/effective SSH/firewall proof; the ten-category three-component matrix; the strongest two genuine critical fixes where found; normal functionality after fixes; residual risks and final checklist.

## Completion gate

All six evaluation criteria need actual proof: root SSH disabled; operational non-root identity with explicit permissions; minimum firewall exposure; ten-category evidence; independent agent audit; every critical finding fixed and reproducible. Unverifiable infrastructure stays blocked, not passed. The user reviews the outcome and controls PR/reviewer/submission actions. The user authorized implementation on 2026-12-01. Container proof does not certify the GitHub-managed host.
