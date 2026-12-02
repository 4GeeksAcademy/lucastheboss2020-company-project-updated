# TrackFlow audit baseline — 1 December 2026

Source baseline: `1a08023`, branch `Milestone-9`. Remediation starts at `8bc1992`.
The evidence uses synthetic accounts and mocked writes; live checks record status codes and permission metadata only. No customer records were deleted or created for the audit.

## Deployment and trust boundaries

Browser → GitHub forwarded HTTPS → Next.js :3000 → private same-origin rewrites → FastAPI :8000. FastAPI uses signed bearer identity and active staff records; SQLModel/PostgreSQL holds operational/RFP data; TinyDB holds local accounts/leads/suppliers. Redis carries Celery jobs, results, quotas and task ownership. Qdrant holds retrieval vectors. RFP workers call the configured model provider. MCP has a separate OAuth issuer/audience/scope boundary and a fixed backend service identity.

The running target is the `shiny-broccoli-g6v77gqppwv2vxq6` Codespace container. Its SSH daemon, file permissions and network namespace are accessible. The underlying GitHub host, provider TLS termination and physical storage encryption are outside this access. Container hardening is never presented as certification of that host.

Implemented surfaces: public logistics site/lead capture; staff login, profile and password reset; lead pipeline; supplier CRUD and rates; incidents and CSV analysis; inventory; telemetry/reporting/background task polling; RAG/knowledge; MCP agent and memory; RFP intake, proposal generation, departmental review and final documents.

Briefing-only capabilities: authoritative customer/brand order ownership, live tracking/customer portal, production returns/refund approvals, dispatch and carrier changes, carrier webhooks and a dedicated tracking SSE service. The agent refuses these high-impact requests; their absence is not a passed production integration test. Internal approved staff share operational data; this is not a multitenant customer portal.

## Before observations

| Control | Actual baseline |
| --- | --- |
| Operational identity | `codespace`, UID/GID 1000; sudo and Docker operational privilege |
| Effective SSH | Port 2222; `PermitRootLogin yes`, `PasswordAuthentication yes` |
| Network | IPv4 and IPv6 INPUT default ACCEPT; local Redis :6379 and Qdrant :6333; web :3000/API :8000 listening on all IPv4 interfaces |
| Secrets | `backend/.env` and `.env.local` mode 666; MCP environment mode 600 |
| Source/logs | `backend/main.py` 666; `backend` and `services` 777; API log 646 |
| Supplier API | Anonymous GET 200 live; synthetic DELETE 204 before any auth check |
| Incident analyses | Anonymous frontend/backend lists 200 live; latest export 404 disclosed empty state instead of authenticating |
| Operational telemetry | Anonymous report 200 live |
| Public registration | Active staff identity immediately created; controlled regression failed |
| Task polling | Authenticated foreign actor reached `AsyncResult`; controlled regression failed |
| JavaScript advisories | 2 critical + 2 high package entries; platform/reachability qualifications in FINDINGS |
| Python advisories | 11 advisory entries in 6 installed packages; includes a duplicated ecdsa advisory |

Machine-readable before evidence: [reproductions](evidence/before/reproductions.json), [npm](evidence/before/npm-audit.json), [Python](evidence/before/python-audit.json). These are sanitized summaries of observed command/test output, not scanner certificates or exploit payload captures.

Existing Project 1 controls remain a baseline: atomic model quotas, input/output/tool guards, fixed tool destinations, owner-scoped RFP documents, independent human decisions, correlated safe traces, secret-source scanning. Its earlier 529-test CI result does not substitute for the new audit run.
