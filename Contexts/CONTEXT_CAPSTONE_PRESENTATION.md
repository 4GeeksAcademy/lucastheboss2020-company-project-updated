# TrackFlow final presentation preparation

User approved implementation on 2026-12-02 after the live presentation-readiness review. Use the existing Milestone-9 branch. No pull request, merge or course submission.

## Approved scope

- Recover the existing Codespace without resetting customer records or storage volumes.
- Start and verify Redis, Qdrant, API, website and the reporting/RFP Celery worker. The previous secure startup omitted the worker; API health alone does not prove workflow readiness.
- Preserve authentication, quota checks, version-specific human approvals, arbitration and durable checkpoints.
- Polish the existing RFP experience: consistent name, compact new-request action, request list before secondary work, stable request/stage links, five workflow stages, authorized reviewer-name picker and readable documents.
- Simplify lead editing, improve titles/navigation and reporting language, keep the approved navy/teal design.
- Prepare a genuine configured-provider example and verify the whole workflow before claiming recording readiness. Do not invent employee approvals, customer adoption, metrics or model performance.

## Presentation

Tell one logistics RFP story in five minutes: customer PDF, extracted requirements and uncertainties, departmental drafts/checks, human decisions, final proposal. Leads are separate from RFPs. Do not imply live carrier/financial integrations.

The user must supply truthful personal Q&A answers, record themselves, sign their own release/opt-out and review the final submission. See docs/presentation/README.md for rehearsal and packaging.

## Initial recovery evidence

Codespace was stopped. Disk had 713–719 MB available (98% used). Existing Redis/Qdrant container writable layers failed previously. Recreated only those service containers with their same named data volumes; both started successfully. No volume removal or business-record reset. Existing application code was 0577801; generated next-env.d.ts was already modified.

## Verification before Codespace synchronization

75 intake/proposal/approval/recovery Python tests passed, including directory access isolation. Typecheck and production build passed. Public, RFP and lead-detail production-preview routes returned HTTP 200. These checks do not substitute for live configured-provider approval/export verification.


## Implementation and live recovery checkpoint

- RFP workspace now has stable request/stage links, automatic selection scrolling respecting reduced motion, a next-action panel, course-sample labels, compact uploads, five stages, scoped reviewer-name lookup and safe readable document rendering. Lead editing is collapsed; navigation titles, sidebar expansion and reporting labels are clearer.
- User explicitly approved two normal-access demo staff accounts on 2026-12-02. Created through public registration and trusted local activation; normal sign-ins and existing protected RFP commands are used. Credentials and short-lived owner tokens remain in the owner-only /tmp/trackflow-presentation directory, outside the repository. These are simulated department decisions on course examples, not real employee endorsements.
- Removed only obsolete downloaded coding-tool package caches and pruned unused dependency caches; free workspace storage increased from about 700 MB to about 2.9 GB. No application volumes or business records deleted.
- Official durable PostgresSaver now uses an explicit prepare_threshold=None connection and the same Supabase pooler's session endpoint for session locks and pipelining. The main business engine also disables Psycopg 3 preparation, including when SQLAlchemy selects Psycopg implicitly from a plain postgresql URL. Runtime confirmed the setting active. Credentials, TLS and business transaction boundaries are unchanged.
- Generator/evaluator source validation remains strict. A single bounded correction handles invalid generator output; JSON wrappers are normalized. Relevance now receives pinned policies and authoritative company rules, including the 48-hour returns floor, and distinguishes provisional requested scope from unsupported firm commitments. Review/revision caps remain enforced.
- Production recording mode builds and serves the real application on port 3000; verified startup includes web, API, Redis, Qdrant and the reporting/RFP worker. Live verification completed on 2026-12-02: configured-provider request 3987327e-f1ae-47ee-9bb9-b3b7ab35a145 reached done, warehouse approved version 1 and reverse approved version 3 through normal demo-account logins. Authenticated final download returned 200 and the Chrome download exists in Downloads. See docs/presentation/LIVE_VERIFICATION.md.
- Earlier Luna and ModaViva rehearsal records, including d20418d8-3b1a-4d1b-a483-cdd23f227d04, are retained with their genuine failed checks and review history. Private rehearsal state now identifies the successful sample above; do not reset counters or force checks to pass.
- Chrome automated file selection is blocked by the extension's file-URL permission. Provided the exact setting instructions. The fresh public course PDF was submitted through the normal authenticated upload API; do not claim that automated browser upload was verified.
