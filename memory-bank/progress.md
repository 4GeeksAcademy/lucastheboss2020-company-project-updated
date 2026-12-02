# TrackFlow Progress

## Capstone presentation readiness — 2026-12-02

- Implemented and pushed actual website improvements, operational recovery, strict model-quality corrections and recording guide on Milestone-9; no PR, merge or submission.
- Running Codespace production build, API, Redis, Qdrant and reporting/RFP worker verified. Durable checkpoints and business database use compatible Psycopg settings without changing credentials or weakening authentication.
- Configured-provider sample 3987327e-f1ae-47ee-9bb9-b3b7ab35a145 completed all three RFP parts. Normal-login demo reviewers approved warehouse v1 and reverse v3, final state done, protected export HTTP 200 and actual Chrome download confirmed. Demo decisions are labelled course simulations.
- Source CI 46970797870 passed at 66016f6. Selected local checks: 109 passed, one skipped; production build and typecheck passed. Prior responsive checks passed at 390px/320px. Final production browser console had no captured errors after 21:09 UTC. Automated browser upload still requires extension file-URL permission; normal authenticated API upload passed.
- Full evidence and recording instructions: docs/presentation/LIVE_VERIFICATION.md and README.md. The user still records, provides personal answers, signs their own release/opt-out and reviews/submits the presentation. Preserve unrelated generated next-env.d.ts modifications.

## Backoffice redesign — Part 4 ready for review (2026-11-27)

- The user authorized the next redesign part after the live navigation review. Implemented the actual BackofficeHome overview, committed as `af1718d` on `Milestone-9`, pushed and fast-forwarded in the running Codespace. Stop for user review before starting the next part. No PR.
- Added live full-pipeline totals (all, new, qualified, proposal stage), compact linked lead rows, existing URL-based search/status/stage/pagination, refresh, grouped operation shortcuts and reporting panel. Totals come from existing authenticated candidate API responses, independent of lead-list filters. Demo reports remain available in a collapsed, explicitly labeled examples section and load on demand.
- Fixed the overview public enquiry link to use the configured website origin or same-origin fallback rather than hardcoded localhost. No API/auth/environment contracts changed for this redesign.
- Local and Codespace typechecks pass. Real signed-in Chrome checks confirmed totals 6/1/2/2, page 2, qualified status, proposal stage, zero-match search and reset. Desktop, 390px and 320px layouts inspected; no horizontal overflow at 320px. Temporary viewport override reset. Actual Codespace overview left open at the top for review.
- Prior fixes `7a3e846` are running: weekly reporting attaches the existing login token; TinyDB shared-handle operations are synchronized to prevent concurrent JSON read errors. 53 auth/storage tests passed in Codespaces, reporting loaded saved pipeline status, incident manager loaded all 97 records after a fresh page load. Existing unrelated Codespace edits remain preserved.

## Codespaces transfer checkpoint — 2026-11-25

- User explicitly requested that all UI work be implemented in Codespaces and continued there, using Chrome. Parts 1–3 actual UI source is now committed and pushed to `Milestone-9`, code commit `9ae8149411e6a270f49ea244ac54342edf95bfed`; remote branch hash was verified after push. No PR opened. Earlier local/uncommitted notes below are historical.
- The running Codespace has NOT been verified or synchronized. Do not claim the remote workspace is updated just because GitHub is pushed. Browser-control runtime fails before reading Chrome tabs with `failed to write kernel assets: The system cannot find the path specified. (os error 3)`, including after reset/retry. GitHub Codespaces API access with existing credentials also lacks access. Continue through Chrome when its connection works, respecting the user's explicit preference.
- Before pulling, inspect the remote branch/worktree and preserve existing Codespace changes (previously `.gitignore`, `services/routers/agent.py`, `services/agent_harness/runtime/`). Do not reset or discard user changes. Sync the existing `Milestone-9` branch, restart its actual UI if needed, then verify the real sections with its configured backend. No fake auth, credential copying, or production/environment changes were made for this transfer.
- Do not advance the next redesign part merely because transfer was requested; preserve one-part-at-a-time review checkpoints.

## Website redesign — Part 3 ready for review (2026-11-25)

- User authorized Part 3 after reviewing Part 2. Stop now for review; do not redesign dashboard/business-page content (Part 4) until instructed.
- Replaced the crowded backoffice header with reusable `BackofficeNavigation`: fixed grouped sidebar, sticky top bar, breadcrumb/page title, contextual Add lead action, profile/password/sign-out menu, current-page indicators, expandable Inventory and Incidents groups, public website link, mobile drawer, Escape/focus restoration, focus containment and inert/background-scroll handling.
- `app/Navigation.tsx` remains an adapter using the existing auth context and route. Authentication/provider/API logic is unchanged. Actual pages use the new chrome; page workflows and content remain intact for subsequent stages.
- Added missing thin combined-app reporting/telemetry page importers and standalone-backoffice knowledge page importer so sidebar destinations resolve in both app surfaces. Existing page components and backend contracts reused.
- Public visual preview at `http://127.0.0.1:3000/uis/website?preview=backoffice-navigation` reuses the real navigation component with explicit sample account/content and local selection callbacks. It does not fetch protected records, modify a real session, or bypass authentication. Actual backoffice remains protected.
- Typecheck and production build pass. Browser checks pass for grouped destinations/current-state markers, submenu expansion, account/Escape behavior, six widths (1440,1024,900,768,390,320 across desktop/mobile checks), mobile focus containment/inert restoration/reduced motion, normal isolated local test login, sticky real top bar, RFP/reporting/telemetry/knowledge/inbound destinations, normal sign-out/token removal, and public-site isolation. Existing public smooth-scrolling regression also passes; no browser runtime errors.
- Local review server intentionally remains on port 3000. Backend fixture used only for tests; no customer credentials or live business updates. Source remains local/uncommitted, no PR opened. Keep build-generated `.next/` changes out of commits and do not restore them while the preview is running.

## Website redesign — Part 2 ready for review (2026-11-25)

- Review adjustment: header and other in-page links now use native smooth scrolling, scoped to the public website. Reduced-motion preference uses instant scrolling. Desktop/mobile browser checks verify animated intermediate positions, correct sticky-header offsets, mobile menu closing, and unchanged scrolling on other screens; production build passes.

- User approved the Part 1 navy/teal palette and explicitly authorized Part 2. Work paused at the user's request and resumed on "continue". Stop now for Part 2 review; do not start Part 3/backoffice navigation until instructed.
- Public website redesigned at both `/` and `/uis/website`: one sticky header, accessible mobile menu, split hero with original operations illustration, three service cards, coverage/location panels, company facts, grouped enquiry form, contact details and footer. Public root metadata corrected; duplicate backoffice header hidden only on public website paths. Backoffice layout and login/authentication logic are unchanged.
- Approved palette, required landing-section order, business information, form fields, exact validation messages, lead payload and Organization structured data retained. Staff links respect existing NEXT_PUBLIC_BACKOFFICE_URL, with relative combined-app fallback; no environment/configuration changes.
- Contact form adds associated inline errors, linked/focused error summary, disabled inputs during submission, and success-panel focus/retained `contact-form` anchor. Simulated browser submission preserves new/intake/Commercial Desk defaults; no real enquiry was sent during checks.
- Typecheck and production build pass. Browser checks pass for both public routes and 1440/1024/768/390/320px widths, no horizontal overflow, section anchors, mobile menu/Escape/focus, inline validation, low-volume warning, 500-character comment limit, successful intercepted submission and Part 1 preview. No browser runtime errors.
- Review URL: `http://127.0.0.1:3000/uis/website?review=part-2`. Next production preview intentionally left running on port 3000 for user review. UI source remains local/uncommitted; no PR opened. Generated `.next/` changes must not be committed or restored while preview is being used.

## Website redesign — Part 1 ready for review (2026-11-25)

- User requires one part at a time; stop after each part for review. Do not begin Part 2 until instructed.
- Shared visual foundations implemented: navy/teal palette, typography, spacing, panels, buttons, fields, focus states and semantic feedback colors. Existing application layouts and business workflows remain in their current structure.
- Interactive review surface: `/uis/website?preview=foundations`. The sample form never sends or saves data. Source remains local pending user review; no PR opened.
- Typecheck and production build pass. Browser checks pass at desktop/tablet/mobile widths, with keyboard focus, reduced-motion behavior, sample validation and existing lead-form validation/low-volume warning/submission using an intercepted test response.
- A local Next.js preview is intentionally left running on port 3000 for user review. Build-generated `.next/` changes are not source changes and must not be committed. Do not restore generated files while the preview is being used.

## Completed

- TrackFlow business context and lead domain model established.
- Public website sections for services, coverage, and company positioning implemented.
- Validated information request form implemented with API submission, success/error states, comments counter, privacy requirement, and low-volume warning.
- Organization Schema.org markup added to the public website.
- Candidate CRUD and notes API implemented.
- Backoffice lead search, status filtering, stage filtering, pagination, and candidate detail links implemented.
- Agent rules, reusable TrackFlow skill guidance, and structured memory-bank documentation added.

## Current Milestone

Milestone 4 evaluation readiness: confirm documentation structure, public lead capture, internal lead operations, API behavior, and production build.

## Next Checks

- Verify the evaluation checklist against all criteria (14/14 passed for incident analysis pipeline).
- Run typecheck and production build before staging.
- Confirm generated build directories remain excluded from commits.

## Recent Completions (Incident Analysis Pipeline)

### Script (`scripts/analyze_incidents.py`)
- ✅ Accepts CSV path as CLI argument
- ✅ Detects invalid records with specific error messages (email, phone, date, category, status, satisfaction score, missing fields)
- ✅ Reports 6+ metrics (total, valid, invalid, category breakdown, status breakdown, satisfaction index)
- ✅ Human-readable console output with clear sections, separators, and alignment
- ✅ Interactive export prompt → saves results.csv (one row per metric)
- ✅ JSON output preserved for API consumption

### Backend API (`app/api/incidents/`)
- ✅ `POST /api/incidents/analyze` — accepts CSV as multipart, returns JSON
- ✅ `GET /api/incidents/results` — retrieve stored analyses (all or by ID)
- ✅ `GET /api/incidents/results/export` — latest analysis as CSV download
- ✅ `GET /api/incidents/results/[id]/export` — specific analysis as CSV download
- ✅ Proper HTTP status codes (400, 404, 500) with descriptive messages

### Frontend (`uis/backoffice/IncidentAnalyzer.tsx`)
- ✅ Drag-and-drop + file input CSV upload
- ✅ Results summary on screen (total, valid, invalid, category/status breakdowns, satisfaction)
- ✅ Export CSV button with blob download
- ✅ Red alert banner with error type aggregation badges (e.g., "3x Invalid email")
- ✅ Expandable invalid record details per row
- ✅ Analysis history navigation
- ✅ Accessible from navigation and BackofficeHome page

### CONTEXT.md
- ✅ Added "Incident Analysis — Expected Results" section with exact values for both test CSV files

### Evaluation
- ✅ 14/14 criteria PASSED (documented in BACKEND_EVALUATION_REPORT.md)

## Recent Completions (Telemetry Foundation — Phase 2)

### Single source of truth (`event-schemas.json`)
- ✅ 35 known telemetry events defined with double-nested property allowlists and `additionalProperties: false` (schema-validated envelope constraints)
- ✅ Role enums (`user`/`manager`/`admin`) and reason enums for login-failed / session-expired / registration-failed events

### Backend telemetry package (`backend/telemetry/`)
- ✅ `core.py` — envelope builder (eventId UUID, ISO-8601 ms UTC timestamp, sessionId/userId default "anonymous", requestId via ContextVar), `emit` with schema validation + auto-flush at 1000, `emit_threshold` with once-per-UTC-day dedupe, `flush` to TELEMETRY_SINK_PATH (JSONL), `reset_state_for_tests` clears buffer/threshold cache **in place** (no stale references across resets)
- ✅ `registry.py` — loads event-schemas.json once (lru_cache), exposes KNOWN_EVENTS + allowlist + `validate_event`
- ✅ `context.py` — warehouse/client/country normalization + client_id slugging (lru_cache), configurable TELEMETRY_LOW_STOCK_THRESHOLD (default 20)
- ✅ `inventory_events.py` — inbound/outbound/threshold/rejection emit helpers + `inventory_context` (returns {} when required context unavailable — PII-safe)
- ✅ `auth_events.py` — login succeeded/failed (sanitised, never carries credentials), registration created/failed, password reset requested/completed (no email/token in events), password changed, session expired/ended + region=ES
- ✅ `middleware.py` — single `TelemetryMiddleware` (replaces old timing decorator, preserves exact log line), honors inbound `X-Request-Id` or generates one (echoed on response), emits `api_latency_recorded` (sampled) / `api_error`, ignores health/docs traffic, 4xx → latency only

### Instrumented endpoints
- ✅ `backend/main.py` — login (succeeded/failed incl. account_disabled), registration (created/email_conflict), forgot_password (issued flag, PII-safe), reset_password (success/failure), change_password (source=profile); `install_telemetry(app)` wired after error handlers
- ✅ `backend/auth.py` — `get_current_user` emits `session_expired` with reason (token_expired / invalid_token / user_inactive / missing_token) via OAuth2 dependency
- ✅ `services/routers/inventory.py` — `inventory_order_created` (inbound), `inventory_order_created` outbound + low-stock `stock_threshold_triggered`, `outbound_order_rejected` with reason (warehouse_mismatch / insufficient_stock / validation_failed); `emit_direct_stock_edit_rejected` + `emit_inventory_discrepancy_detected` imported for the batch-audit/direct-write milestone (no call site yet)

### Verification
- ✅ 139/139 tests pass (includes 21 telemetry tests: registry floor, normalization, envelope validation, HTTP-level auth sanitisation + X-Request-Id correlation)
- ✅ All modified files compile (`py_compile`); `npm run typecheck` clean
- ✅ End-to-end probe (deleted after use) confirmed 401/500 correlation + JSONL sink flush

### Telemetry Plan doc persisted (evaluation closure)
- ✅ `docs/TELEMETRY_PLAN.md` created and grounded 1:1 against `event-schemas.json` (35 events: hypothesis → decision for every event, stream/batch justification by business urgency, PII & sanitisation table, risks & exclusions, implementation notes, consistency statement)
- ✅ Closes the eval-criteria gaps #3 / #6 / #7 / #9: the plan the evaluation cross-references now exists in the repo

## Next Checks (Telemetry)
- Frontend instrumentation (Phase 3) — browser telemetry events per the plan
- Batch jobs: nightly inventory audit → `inventory_discrepancy_detected`; direct-write guard → `direct_stock_edit_rejected`
- Stream vs batch delivery, redaction pipeline, archival at the storage layer
- Wire `direct_stock_edit_rejected` / `inventory_discrepancy_detected` call sites at their milestone (helpers already imported)

## Recent Completions (Telemetry — Phase 3 Storage + Resubmit)
- ✅ `scripts/create_telemetry_table.sql` — append-only `telemetry_events` DDL (identity PK, `event_id` UNIQUE, indexed timestamp/event_type/GIN tags, RLS anon/auth insert + auth select)
- ✅ `services/telemetry_storage.py` — psycopg2 `execute_values` bulk insert with `ON CONFLICT (event_id) DO NOTHING`; DSN from `TELEMETRY_DATABASE_URL`/`DATABASE_URL` (PostgreSQL-only, RuntimeError otherwise); `derive_service` from event_type prefix
- ✅ `services/routers/telemetry.py` — POST `/telemetry/events` loose per-event Pydantic validation → `{received, stored, rejected}`; GET `/telemetry/report` (Phase 4) cached metrics
- ✅ `backend/main.py` — removed hardcoded-credential `/telemetry/events` handler
- ✅ **Resubmit: allowlist trimming before insert** — `trim_properties_to_allowlist` in storage drops out-of-plan `properties` keys (per `get_properties_allowlist`) before writing `tags` JSONB; endpoint contract unchanged
- ✅ `scripts/seed_telemetry_proof.py` + `docs/telemetry-phase3-proof.md` — seed+verify+trimming-evidence tooling for the Supabase screenshot proof
- ✅ Verification: 179/179 tests pass (49 telemetry incl. 16 telemetry-events tests, 5 new trimming tests); ruff clean on changed files


## Supplier directory redesign review checkpoint (2026-11-27)
- Implemented on `Milestone-9`; no pull request. Stop here for the user's review before another redesign part.
- Added scoped supplier-page styles: aligned country/category filters, clear table spacing, category chips, status badges, compact Activate/Suspend actions, and responsive supplier cards below 700px.
- Preserved the 28px pencil controls and existing supplier API contracts. Registration uses a two-column desktop form and single-column phone form, with associated field labels. Loading/error messages keep the page shell visible; filtered empty results have specific guidance.
- Verification: `npm run typecheck` passed locally and in Codespaces. The real forwarded port-3000 page loaded all 15 suppliers; Spain returned 7; Spain + Warehouse Supplies showed the filtered empty state; Clear filters restored 15. Rate edit opened and Cancel closed without writing data. Registration opened/closed on desktop and at 320px. Chrome screenshots verified desktop and 390px supplier cards; 390px and 320px had no document horizontal overflow. Temporary viewport overrides were cleared.
- The console's remaining React warning references extension-injected body attributes (`__processed_*`, `bis_register`). No supplier request failure was observed. Do not suppress application errors or weaken authentication to hide this extension warning.
- Source change: `a6274d0`, pushed and pulled into the actual Codespace. Existing unrelated Codespace edits and generated `.next` output were preserved.


## Final project 1 — secure AI practices (2026-11-30)

- Implemented code commit `43e99d2` on Milestone-9; see `Contexts/CONTEXT_FINAL_PROJECT_1_SECURITY.md` and `docs/security-practices/` for scope, inventory, NIST report, checklist and presentation commands. Website redesign paused; no PR/merge/submission.
- Shared atomic Redis budgets cover model-triggering APIs; direct knowledge reuses CX guards; RFP external payloads checked before model calls; high-impact chat requests require human handoff; safe correlated security/model/job/human-decision logs and source scanning added. Generated build/runtime artifacts are untracked, with Codespace audit DB backed up and restored.
- Actual Codespace: 22 security tests pass with real Redis. GitHub run 46538364442: all 529 tests, source scan, typecheck and production build pass.
- Live UI/provider walkthrough remains blocked by repeated browser-control timeouts after startup commands; do not describe it as verified. Existing integration/production prerequisites remain explicit in the report's risk register.

Security delivery recovery: Chrome connection recovered and the actual forwarded app login screen was observed. Signed-in verification now awaits normal user login. No live provider result is claimed.


## Security practices — live verification closed (2026-12-01)

- Actual Codespace backend health HTTP 200 and normal login verified. Configured provider returned cited Spain/US policy answers before and after four blocked attack/human-review requests. Verified safe correlated traces, existing RFP list and saved intake detail. No business records or financial/shipment actions modified.
- docs/security-practices/live-verification.json records exact live evidence; checklist's signed-in smoke is passed. Prior 529 CI tests/build and 22 Codespace security tests remain the implementation regression evidence. No new PR/merge/submission; Milestone-9 only. Production prerequisites remain documented separately.

## Final project 2 - OWASP implementation (2026-12-01)

- Milestone-9 only, no PR/merge/submission. See docs/owasp-audit/README.md, FINDINGS, 30-row OWASP_REPORT, SERVER_HARDENING and CHECKLIST.
- Fixed anonymous supplier/incident-analysis/telemetry access, public automatic staff admission, and task owner/error handling. Public enrollment is pending; trusted local operator approval required. Existing active accounts preserved.
- Patched Next 15.5.29 in all three locks, PostCSS/transitive dependencies, migrated HS256 backend auth/reset from python-jose to PyJWT; uv lock/export updated. No known installed Python or JS advisories in tested targets.
- CI run 46730229166 passed the expanded 650 Python tests, 10 Jest tests, source audit, typecheck, production build and dependency scans. Actual Codespace uses Next 15.5.29 and non-root API.
- Applied container SSH/root denial, separate trackflow-ops routine identity, code/log/config permissions and IPv4/IPv6 firewall; nine isolated-peer network probes passed. Actual Codespace passed 32 focused tests. Staff supplier/telemetry/RFP screens and cited policy answer/refusal verified. Managed host and production image are separately bounded, not certified.
