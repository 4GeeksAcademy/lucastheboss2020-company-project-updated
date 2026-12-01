# TrackFlow — OWASP audit delivery

Implemented on **Milestone-9**, in the existing company monorepo. No new branch, PR, merge or course submission. User controls review and submission.

After stopping/starting the existing Codespace, restore the protected app with `bash scripts/start_codespace_secure.sh`. This applies the firewall before starting services and preserves existing data; see SERVER_HARDENING for first-time SSH setup and the hosting boundary.

- [Findings and fixes](FINDINGS.md): two independently reproduced critical admission/authorization failures, further access/privacy fixes, dependencies and residual risks.
- [Thirty-assessment report](OWASP_REPORT.md): ten OWASP 2021 categories × frontend/backend/agent, plus an explicitly labelled 2025 supplement.
- [Concrete source evidence](SOURCE_EVIDENCE.md): files/functions/line links.
- [Server hardening](SERVER_HARDENING.md): applied container controls, real SSH/IPv4/IPv6 probes, permissions, rollback and managed-host limits.
- [Baseline](BASELINE.md), [before evidence](evidence/before/), [after evidence](evidence/after/), [verification record](verification.json), [15-item course checklist](CHECKLIST.md).

## What changed

Anonymous users cannot administer suppliers, access incident-analysis endpoints or read operational telemetry. New public staff registrations await trusted approval. Task results are authorized against the initiating account before storage access and do not expose exception details. Existing staff, business data and normal UI flows are preserved. Backend auth/reset tokens retain their HS256 contract while using the patched JWT dependency stack. Next.js and all UI locks are updated, including the asynchronous route parameters required by Next 15.

New staff approval is intentionally an administrative action. Stop the single-process TinyDB API, verify the person's TrackFlow employment/role out of band, then run:

```bash
python -m backend.approve_user approved-person@example.com
```

Restart the API with its existing configuration. This activates only that existing regular account, never promotes a role. Pending registrations cannot log in or access model APIs. Existing active accounts were not deactivated.

## Reproduce application checks

Use the existing locked environment and disposable test services. No real provider key is required for deterministic CI:

```bash
uv sync --locked --group dev
uv run --no-sync python -m pytest tests/security backend/tests -q --tb=short
npm ci
npm test
npm run typecheck
npm run build
npm audit
npm audit --prefix uis/website
npm audit --prefix uis/backoffice
uvx --from pip-audit==2.10.1 pip-audit --path .venv/lib/python3.14/site-packages --progress-spinner off
uv run --no-sync python scripts/audit_security_sources.py
```

Tests needing Redis/PostgreSQL use the existing CI services and environment; see `.github/workflows/rfp-intake.yml` for the complete 650-Python-test workflow including real Redis quotas and PostgreSQL concurrency/recovery. The audit path above is Linux CPython 3.14-specific; Windows environments use `.venv/Lib/site-packages`. The source scanner does not scan all Git history, arbitrary binary data or external vaults.

## Presentation sequence

1. Show the tested deployment boundary and [baseline](BASELINE.md). Distinguish Codespace controls from GitHub host infrastructure.
2. Run the hardening verifier. Show `trackflow-ops` without sudo/Docker, root SSH denied, secret read denied, log read permitted, and the nine network checks.
3. Show F01's controlled anonymous supplier DELETE: 204 on the baseline fixture, 401 after the fix; approved staff still list suppliers. Never delete a real supplier for the demo.
4. Show F02's baseline public registration immediately active, then the pending-account denial and trusted-approval positive control. Explain why adding login checks alone would not close public self-admission.
5. Show the independent agent lane, scope/input/output guards and owner-scoped RFP review tests; use a normal cited policy answer and a refused foreign-order request.
6. Open the current successful CI run and zero-advisory records; show the checklist and remaining hosting/production responsibilities.

To replay the two critical before cases, use a disposable worktree at `1a08023`, copy the current `tests/security/test_operational_access.py` and `backend/tests/test_registration_boundary.py` into their corresponding test folders, and run only `test_anonymous_cannot_read_or_delete_suppliers` and `test_public_registration_cannot_enter_backoffice`. These probes are baseline-compatible and fail on anonymous DELETE 204 and active public registration, respectively. Keep the runner's account/data stores synthetic. The remaining after tests rely on newly added modules and should run on the patched revision. No fabricated RCE payload or inflated scanner severity is used.
