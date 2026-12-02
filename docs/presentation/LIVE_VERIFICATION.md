# Presentation verification — 2026-12-02

## Completed live example

- Request: `3987327e-f1ae-47ee-9bb9-b3b7ab35a145`, ModaViva course sample, final status **done**.
- Public course PDF submitted to the normal authenticated upload API; the existing configured provider generated analysis and proposals. No fixture model or forced checks were used.
- Automated quality checks completed with the existing revision limits. Warehouse version **1** and reverse-logistics version **3** were approved through two normal-login demo reviewer accounts explicitly authorized by the user.
- Final protected Markdown download returned **HTTP 200**. The real Chrome download button also produced `trackflow-proposal-3987327e-f1ae-47ee-9bb9-b3b7ab35a145.md` in Downloads (5,655 bytes).
- The final website displays the EUR proposal with readable headings and tables, qualified commercial assumptions, and a clear course-example label. These approvals are simulated department decisions, not employee endorsements or a customer offer.

[Open the completed example](https://shiny-broccoli-g6v77gqppwv2vxq6-3000.app.github.dev/uis/backoffice/rfp?ticket=3987327e-f1ae-47ee-9bb9-b3b7ab35a145&stage=final). Normal sign-in and the running Codespace are required.

## Software and interface checks

- [Full source CI passed](https://github.com/4GeeksAcademy/lucastheboss2020-company-project-updated/actions/runs/46970797870) at application commit `66016f605df15f0a34d49f5935ab8b4a1593ecc7`: regression suites, PostgreSQL workflow tests, typecheck and production build.
- Selected local suite: **109 passed, 1 skipped** (the local real-Redis fixture was unavailable). Do not add overlapping earlier test totals.
- Codespace production startup verified web, API, Redis, Qdrant and the reporting/RFP worker. Confirmed compatible durable checkpoint and business database connections.
- Normal browser sign-in, saved request selection and stage links, refresh, readable final document and download verified. Earlier RFP checks at 390px and 320px had no document horizontal overflow; temporary viewport overrides were reset.
- No captured browser console errors after the production verification cutoff of 21:09 UTC. Earlier development warnings came from extension-injected attributes; they were not suppressed in application code.
- Knowledge Assistant answered the Spain return-window question with **30 days** and a Returns Policy source citation.

## Boundaries for recording

- Automated Chrome file selection is blocked until the ChatGPT extension's **Allow access to file URLs** permission is enabled. Do not describe that automated upload check as passed. The authenticated API upload and subsequent live workflow passed.
- Keep the existing failed rehearsal records and their genuine history. No review counters, business records or storage volumes were reset.
- Credentials and short-lived tokens are outside source control in restricted runtime files. Do not display them on camera.
- The Codespace URL is a development environment and can stop or require renewed sign-in. Use the recording preflight in [the guide](README.md).
- The user still rehearses, records their presentation, supplies truthful personal answers, signs their own release/opt-out and reviews the submission. No PR, merge or course submission was performed.
