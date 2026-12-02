# Findings and remediation register

Severity is the auditor's assessment of the demonstrated TrackFlow path, separate from a package advisory's published severity. No destructive request was sent to live supplier records. Before cases are retained in [baseline reproductions](evidence/before/reproductions.json); the README explains how to replay the baseline-compatible critical probes in a disposable checkout.

## F01 — Anonymous supplier administration — Critical

**Category:** 2021 A01; backend. **Actor:** no account/token. `services/suppliers/api.py` exposed supplier list/detail/create/rate/status/delete directly and through Next rewrites without authentication. Synthetic DELETE `/suppliers/1` returned 204 and invoked the mocked delete function. Live read returned 200. Full unauthenticated supplier deletion and contractual-rate changes create broad business integrity and confidentiality impact; critical classification does not claim code execution.

**Fix:** router-level `Depends(get_current_user)` protects every method in both the standalone and combined application. Existing active staff remain legitimate operators; the frontend already sends their bearer token. **After:** anonymous list/delete 401 before data access; approved staff list 200. Test: `tests/security/test_operational_access.py::test_anonymous_cannot_read_or_delete_suppliers` and its positive control. Authentication cannot be bypassed by using the direct backend URL.

## F02 — Public enrollment automatically grants internal staff access — Critical

**Category:** A01/A04/A07; frontend/backend, agent entry boundary. `POST /users` called `create_user()` with `is_active=True`; public registration then logged the user straight in. An arbitrary registrant could obtain the same internal access as regular TrackFlow staff, including protected operational mutations and model APIs. This is an independent admission-boundary failure: merely adding authentication to F01 would not stop it.

**Fix:** public registration creates an inactive request. The form acknowledges pending approval and never tries automatic login. A trusted operator verifies staff identity and uses `python -m backend.approve_user EMAIL` while the single-process TinyDB API is stopped. Approval grants the existing regular staff role, never administrator. Existing active accounts and hashes are preserved. **After:** pending registration returns `is_active=False`; login fails 403; operator-approved synthetic account receives a valid token. Tests: `backend/tests/test_registration_boundary.py`. The service-layer `create_user()` default remains for trusted seed/test provisioning; the only public route explicitly sets inactive.

## F03 — Unauthenticated incident analysis and telemetry — High

**Category:** A01/A05; frontend/backend. Frontend list/export/analyze routes and backend `/incidents/analyses` routes lacked auth; telemetry report was also anonymous. Live lists/report returned 200 before remediation. Exports returned 404 for empty data without first authenticating. Upload invokes bounded Python analysis, not a shell, but was available anonymously.

**Fix:** shared frontend token verification before parsing uploads or accessing data; backend analysis router and telemetry-report authentication. Telemetry UI now sends the existing staff header. Public telemetry ingestion remains public because pre-login/site events need it; untrusted events cannot be evidence of staff authorization. **After:** anonymous 401; rejected token 401; unavailable verifier 503; staff list succeeds. Tests: `src/security/incident-auth.test.ts`, `tests/security/test_operational_access.py`, existing incident-manager and telemetry-report regressions.

## F04 — Task results lack owner enforcement; raw exception disclosure — High

**Category:** A01/A05. `/tasks/{task_id}` promised ownership but never checked it. Any active user knowing another task UUID could fetch its result/state and exception text, potentially including internal connection details.

**Fix:** server-generated UUID and hashed authenticated owner written to Redis before dispatch, with the result retention window. Polling checks that server-written record before result or DLQ access. Unknown/foreign/expired ownership returns indistinguishable 404; storage failure 503. Failed/retrying tasks return generic operator-safe text. UUIDs cannot be registered by callers. Historical ownerless tasks fail closed; rerun a report if its old status is needed. Tests: `tests/security/test_task_access.py` (foreign denial before lookup, legitimate owner, Redis failure, exception redaction). Ownership lasts 24 hours from dispatch; polling is not a permanent archive.

## F05 — Container SSH, permission and network defaults — High

**Category:** A02/A05. Effective root/password SSH permitted; source was other-writable; secret files were world-readable/writable; network INPUT accepted all new traffic. Effective remediation/probes/rollback are in [SERVER_HARDENING.md](SERVER_HARDENING.md). No claim is made that an attacker knew a root credential, or that a permissive container rule proves all ports were publicly forwarded.

## F06 — Vulnerable dependencies — Advisory severities up to Critical

**Category:** A06/2025 supply chain. Updated all three Next manifests/locks to 15.5.29 and patched PostCSS override; updated transitive command-spawn/source-map dependencies. Migrated backend JWT/reset verification from python-jose to the already-used PyJWT crypto library while retaining HS256 tokens and expiry behavior. Updated available Python DNS/ASN.1/version-parser/Tornado fixes in the lock/export. Removed unused python-jose/ecdsa dependencies, which had unfixed advisories; their HMAC-confusion/ECDSA-signing paths were not demonstrated in this HS256-only application.

Published critical Windows Next and cross-spawn advisories are platform-specific; the Codespace runs Linux. Image-optimizer advisories have their own format/library preconditions. They are not counted as two demonstrated remote-code-execution fixes. See the exact advisory links/ranges in [before npm evidence](evidence/before/npm-audit.json). **After:** zero known npm/Python advisories in tested environments; compatible Next 15 async route migration, auth/reset regressions, typecheck and production build. Audits are point-in-time checks, not proof against undisclosed vulnerabilities.

## F07 — Wildcard CORS and absent browser headers — Medium

**Category:** A05. Replaced wildcard credentialed CORS with explicit localhost defaults or `CORS_ALLOWED_ORIGINS` entries; wildcard entries are discarded. Bearer authentication does not require credentialed cookies. Same-origin forwarded deployment needs no permissive cross-origin setting. Added anti-framing, MIME sniffing, referrer, device-permission and limited CSP directives. CSP blocks objects/framing/base manipulation; it is **not** a strict script nonce policy. HSTS/TLS termination belongs to the HTTPS ingress provider. Full source/export scans do not certify historical Git secrets.

## Remaining risks and limits

- The container is a development target. `codespace` retains sudo/Docker privileges; GitHub host controls, TLS and persistent firewall policy after a rebuild need the hosting owner. A production service identity must have neither sudo nor Docker membership.
- General login/reset/public-lead/telemetry abuse needs a provider/ingress rate policy; model calls already have atomic account quotas. Browser tokens remain in localStorage and rely on avoiding XSS; HttpOnly session migration and strict script CSP are future design work.
- Internal staff currently share operational datasets. Before adding customer-facing brand accounts, implement authoritative tenant/order grants everywhere. Current customer-sensitive agent operations fail closed.
- Backups, central alert delivery, retention schedules and provider contractual review remain operational responsibilities; source review cannot demonstrate them.
- The added hardened API Dockerfile is a production recipe, **not the running Codespace deployment**. No fresh large image build is claimed on the nearly-full Codespace disk.

Every confirmed critical application finding above has an implemented regression-tested fix. The final checklist distinguishes observed controls from hosting dependencies; it does not silently mark those dependencies passed.
