# TrackFlow recording guide

The completed course example is ready for rehearsal: [open the approved proposal](https://shiny-broccoli-g6v77gqppwv2vxq6-3000.app.github.dev/uis/backoffice/rfp?ticket=3987327e-f1ae-47ee-9bb9-b3b7ab35a145&stage=final). The Codespace must be running and normal sign-in is required. See [verified results and limitations](LIVE_VERIFICATION.md). Use its five stage buttons to tell the story; clearly explain that department reviewers are demo accounts.

## One story, five minutes

| Time | Screen and explanation |
|---|---|
| 0:00–0:30 | Camera: problem, Lucas, TrackFlow, what it helps achieve. |
| 0:30–1:30 | Brief public-site context; Sales, warehouse and carrier teams need to understand requests and coordinate a proposal. |
| 1:30–1:45 | RFP proposals → New request: show one clearly identified example PDF. |
| 1:45–2:10 | Analysis: customer requirements, missing information and source evidence. |
| 2:10–2:40 | Drafts: department output, readability/relevance/company-rule checks. |
| 2:40–3:05 | Human review: authorized assignments and exact-version decisions. |
| 3:05–3:30 | Final proposal: readable document and authenticated Markdown download. |
| 3:30–4:15 | Engineering: background work, durable recovery and human control of commitments. Explain one real tradeoff. |
| 4:15–5:00 | Camera: answer all three personal questions in the open 4Geeks module. Use its exact questions, truthful complete answers and two-second pauses before/after each. |

Never claim unmeasured time savings, automatic lead-to-RFP integration, real employee sign-off on simulated examples, or live shipment/refund integrations. Clearly identify sample records. A previously completed real request is acceptable for showing a long workflow; explain any time jump.

## Cold-start and recording preflight

The workspace includes **Start TrackFlow services** under **Terminal → Run Task**. It uses the same secure startup script for the web, API, storage and worker. On opening the folder, VS Code can offer to allow automatic tasks for this workspace; accept only for this repository if you want automatic startup. Until allowed, run the task manually. This does not prevent GitHub from stopping an idle Codespace, and closing/reopening only the website does not reopen the workspace. Wait for the ready message before rehearsing.

1. Open the existing Codespace on Milestone-9. For recording, run `bash scripts/start_codespace_secure.sh --recording` from its repository terminal. This reapplies container protections, starts storage, the RFP worker and API, stops only this checkout's verified Next.js preview and builds/starts the production website on port 3000. It must report the worker ready, not just API health. A recording build requires at least 1 GB free. For ordinary development, omit `--recording`.
2. If Docker reports a writable-layer failure, preserve named data volumes and diagnose first. Do not run volume deletion/prune/reset commands. Current disk pressure also needs monitoring: `df -h /workspaces`.
3. Open the forwarded port-3000 website in Chrome. Log in off camera. Do not show credentials, environment files or private customer information.
4. Open a saved request. Each stage has a stable URL containing the request and stage. Rehearse Analysis → Drafts → Human review → Final proposal. Ensure the provider has actually returned output and the current versions have genuine authorized approvals.
5. Download the final document using the normal button. Check its customer, currency, scope and unresolved assumptions. Approval/quality safeguards must remain active.
6. If including Knowledge Assistant, verify a grounded normal answer and source citations. A protection-service-unavailable error is not a successful safety demonstration.
7. Use a production preview or clean recording browser to investigate extension-related hydration warnings. Do not hide genuine errors. Test clear microphone audio, camera lighting and readable zoom.
8. Rehearse aloud twice and time the full recording. Keep empty analytics screens out of the main story unless they have useful, honestly labelled results.

## Submission packaging

Use the instructor's current [capstone instructions](https://github.com/4GeeksAcademy/ai-engineering-syllabus/blob/main/content/projects/ai-eng-capstone-project/README.md).

- Landscape video, around five minutes, MP4 preferred, 1080p where possible; visible and audible presenter.
- One permanent folder with `FirstnameLastname-TrackFlow.mp4`, a 1–2 sentence `FirstnameLastname-TrackFlow-description.txt` (or .md), and the signed media-release PDF/image or permitted private-use opt-out.
- The presenter signs their own release. Public marketing permission is optional under the course instructions.
- Verify instructor access to every file, copy the permanent folder link through Share, and submit in the designated LMS field. Do not put the video binary in GitHub or send it as an email submission.
- Add the approved folder link to the monorepo README only after the user has prepared it. Do not invent a URL or submit on the user's behalf.

## Verification boundaries

Automated fixtures prove behavior; they are not evidence of live provider availability or real employee approval. Keep live verification and remaining blockers explicit in the delivery notes.

## Approved demo staff and rehearsal

On 2026-12-02 the user explicitly authorized two labelled demo accounts with normal backoffice access. The operator rehearsal in `scripts/prepare_presentation_demo.py` requires an explicit staff-access flag before creating those accounts. It uses public registration, trusted local activation, normal password sign-ins and the same protected RFP commands as the website. It operates only on its saved `presentation-example-` request. No fixture model, minted user token, forced pass or direct RFP state update is used. Decisions by these accounts are simulated department decisions for a course example, not actual employee endorsements or a customer offer.

Runtime credentials, short-lived owner token, logs and downloaded proposal are stored under the owner-only `/tmp/trackflow-presentation/` directory, never in source control. Do not show that directory's credential files during recording. The demo staff accounts persist in the existing account database; do not reset unrelated accounts.
