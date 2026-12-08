"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import styles from "./RfpWorkspace.module.css";
import { trackFlowAuthHeaders } from "../../src/utils/auth-headers";
import { fetchJson, userSafeErrorMessage } from "../../src/utils/api-errors";
import type { RfpTicket } from "../../src/types/rfp-intake";
import ProposalReview from "./ProposalReview";
import ApprovalReview, { ApprovalInbox } from "./ApprovalReview";
import { watchRfpEvents } from "../../src/utils/realtime";
type View = "request" | "analysis" | "drafts" | "review" | "final";
const views: {id: View; label: string}[] = [{id:"request",label:"Request"},{id:"analysis",label:"Analysis"},{id:"drafts",label:"Drafts"},{id:"review",label:"Human review"},{id:"final",label:"Final proposal"}];
const API = "/api/backend/rfp/tickets";
const field = (value: string | null | undefined) =>
  value || "Not stated — needs clarification";
export default function RfpIntake() {
  const [tickets, setTickets] = useState<RfpTicket[]>([]),
    [selected, setSelected] = useState<RfpTicket | null>(null);
  const [selectedId, setSelectedId] = useState(""),
    [offset, setOffset] = useState(0),
    [file, setFile] = useState<File | null>(null);
  const [approvalTicketId, setApprovalTicketId] = useState("");
  const [loading, setLoading] = useState(true),
    [uploading, setUploading] = useState(false),
    [retrying, setRetrying] = useState(false),
    [error, setError] = useState("");
  const [view, setView] = useState<View>("analysis");
  const [showUpload, setShowUpload] = useState(false);
  const [connection, setConnection] = useState("Connecting…");
  const notificationConnection = useRef(connection);
  notificationConnection.current = connection;
  const [arrival, setArrival] = useState("");
  const seenArrivals = useRef(new Set<string>());
  const liveTickets = useRef(tickets);
  liveTickets.current = tickets;
  const loadSequence = useRef(0);
  const workflow = useRef<HTMLElement>(null);
  const hasSelected = Boolean(selected);
  useEffect(() => {
    if (hasSelected || approvalTicketId) workflow.current?.scrollIntoView({
      block: "start", behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
    });
  }, [selectedId, approvalTicketId, hasSelected]);
  const selectRequest = (id: string, stage: View = "analysis", reviewer = false) => {
    ++loadSequence.current;
    setSelectedId(reviewer ? "" : id);
    setApprovalTicketId(reviewer ? id : "");
    setSelected(null);
    setView(stage);
    const url = new URL(window.location.href);
    url.searchParams.delete("ticket"); url.searchParams.delete("review");
    url.searchParams.set(reviewer ? "review" : "ticket", id);
    url.searchParams.set("stage", stage);
    window.history.pushState(null, "", url);
  };
  function changeView(stage: View) {
    setView(stage);
    const url = new URL(window.location.href);
    url.searchParams.set("stage", stage);
    window.history.replaceState(null, "", url);
  }
  useEffect(() => {
    const restore = () => {
      ++loadSequence.current;
      const query = new URL(window.location.href).searchParams;
      setSelectedId(query.get("ticket") || "");
      setApprovalTicketId(query.get("review") || "");
      const stage = query.get("stage");
      setView(views.some(v => v.id === stage) ? stage as View : "analysis");
      setSelected(null);
    };
    restore();
    window.addEventListener("popstate", restore);
    return () => window.removeEventListener("popstate", restore);
  }, []);
  const input = useRef<HTMLInputElement>(null);
  const load = useCallback(
    async (signal?: AbortSignal, includeList = true) => {
      const sequence = ++loadSequence.current;
      const headers = trackFlowAuthHeaders();
      const [list, detail] = await Promise.all([
        includeList ? fetchJson<{ items: RfpTicket[] }>(
          API + "?offset=" + offset + "&limit=30",
          { headers, cache: "no-store", signal },
        ) : Promise.resolve(null),
        selectedId
          ? fetchJson<RfpTicket>(API + "/" + encodeURIComponent(selectedId), {
              headers,
              cache: "no-store",
              signal,
            })
          : Promise.resolve(null),
      ]);
      // Keep existing workflow progress fresh without polling every completed
      // ticket or reloading the entire list for each arrival.
      const activeUpdates = !includeList ? await Promise.all(liveTickets.current
        .filter(t => ["analyzing", "drafting", "under_evaluation"].includes(t.status) && t.ticket_id !== selectedId)
        .map(t => fetchJson<RfpTicket>(API + "/" + encodeURIComponent(t.ticket_id), { headers, cache: "no-store", signal }))) : [];
      if (!signal?.aborted && sequence === loadSequence.current) {
        if (list) setTickets(list.items);
        else if (activeUpdates.length || detail) setTickets(current => current.map(t =>
          (detail?.ticket_id === t.ticket_id ? detail : activeUpdates.find(update => update.ticket_id === t.ticket_id)) ?? t));
        setSelected(detail);
        setLoading(false);
        setError("");
      }
    },
    [offset, selectedId],
  );
  const liveContext = useRef({ load, offset });
  liveContext.current = { load, offset };
  useEffect(() => {
    const controller = new AbortController();
    void watchRfpEvents(controller.signal, async event => {
      if (event.event === "stream_ready") {
        await liveContext.current.load(controller.signal);
        return;
      }
      if (event.event !== "rfp_ticket_created") return;
      const payload = JSON.parse(event.data) as { ticket_id: string };
      if (seenArrivals.current.has(payload.ticket_id)) return;
      // Fetch just this ticket, preserving the canonical list/detail contracts.
      const ticket = await fetchJson<RfpTicket>(API + "/" + encodeURIComponent(payload.ticket_id), {
        headers: trackFlowAuthHeaders(), cache: "no-store", signal: controller.signal,
      });
      seenArrivals.current.add(payload.ticket_id);
      if (seenArrivals.current.size > 2000) seenArrivals.current.delete(seenArrivals.current.values().next().value!);
      setArrival(ticket.ticket_id);
      if (!liveContext.current.offset) setTickets(current => [ticket, ...current.filter(t => t.ticket_id !== ticket.ticket_id)].slice(0, 30));
    }, setConnection);
    return () => controller.abort();
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    let first = true;
    const refresh = () => {
      if (document.visibilityState !== "hidden")
        void load(controller.signal, first || notificationConnection.current !== "Live notifications connected").catch((e) => {
          if (!controller.signal.aborted) {
            setError(userSafeErrorMessage(e, "Could not load RFP tickets."));
            setLoading(false);
          }
        });
      first = false;
    };
    refresh();
    const timer = setInterval(refresh, 5000);
    return () => {
      controller.abort();
      clearInterval(timer);
    };
  }, [load]);
  async function upload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) return;
    if (
      !file.name.toLowerCase().endsWith(".pdf") ||
      file.size > 10 * 1024 * 1024
    ) {
      setError("Choose a PDF no larger than 10 MB.");
      return;
    }
    setUploading(true);
    setError("");
    try {
      const body = new FormData();
      body.append("file", file);
      const result = await fetchJson<RfpTicket>(API, {
        method: "POST",
        headers: trackFlowAuthHeaders(),
        body,
      });
      selectRequest(result.ticket_id);
      setShowUpload(false);
      setSelected(result);
      setOffset(0);
      setFile(null);
      if (input.current) input.current.value = "";
    } catch (e) {
      setError(
        userSafeErrorMessage(
          e,
          "Upload could not be completed. Check the ticket list before retrying.",
        ),
      );
    } finally {
      setUploading(false);
    }
  }
  async function retry() {
    if (!selected) return;
    setRetrying(true);
    try {
      const result = await fetchJson<RfpTicket>(
        API + "/" + selected.ticket_id + "/retry",
        { method: "POST", headers: trackFlowAuthHeaders() },
      );
      setSelected(result);
      setError("");
    } catch (e) {
      setError(userSafeErrorMessage(e, "Could not retry this ticket."));
    } finally {
      setRetrying(false);
    }
  }
  return (
    <section className={styles.workspace}>
      <header className={styles.heading}>
        <span className="badge green">TrackFlow commercial team</span>
        <h1>RFP proposals</h1>
        <p>
          Upload a customer’s logistics request. TrackFlow will identify the
          services, prepare department drafts, and bring the proposal through human review.
        </p>
        <button type="button" onClick={() => setShowUpload(!showUpload)} aria-expanded={showUpload} aria-controls="new-rfp-request">{showUpload ? "Close upload" : "+ New request"}</button>
      </header>
      <div role="status" aria-live="polite"><small>{connection}</small>
        {arrival && <p>New customer RFP received. <button type="button" onClick={() => { setOffset(0); selectRequest(arrival); setArrival(""); }}>Open request</button> <button type="button" onClick={() => setArrival("")}>Dismiss</button></p>}
      </div>
      {showUpload && <section id="new-rfp-request" className="panel" aria-label="Upload a logistics request">
        <h2>New request</h2>
        <form onSubmit={upload}>
          <label className="field" htmlFor="rfp-pdf">
            <span>Customer request PDF</span>
            <input
              ref={input}
              id="rfp-pdf"
              type="file"
              accept="application/pdf,.pdf"
              required
              disabled={uploading}
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
          </label>
          <p className="message">
            Text PDFs only · up to 10 MB and 80 pages. Processing continues
            after you leave this screen. One upload creates one ticket.
          </p>
          <button type="submit" disabled={!file || uploading}>
            {uploading ? "Saving upload…" : "Upload and analyze"}
          </button>
        </form>
      </section>}
      {error && (
        <div className="message error" role="alert">
          {error}
          <button
            type="button"
            className="secondary"
            onClick={() =>
              void load().catch(() =>
                setError("The service is still unavailable."),
              )
            }
          >
            Refresh tickets
          </button>
        </div>
      )}
      <section className="panel" aria-label="RFP ticket list">
        <h2>Your requests</h2>
        {loading && <p role="status">Loading requests…</p>}
        {!loading && !tickets.length && (
          <p>No requests yet. Choose New request to upload a customer PDF.</p>
        )}
        <div style={{ overflowX: "auto" }}>
          <table
            style={{
              width: "100%",
              textAlign: "left",
              borderSpacing: "0 12px",
            }}
          >
            <thead>
              <tr>
                <th>Request</th>
                <th>Status</th>
                <th>Progress</th>
                <th>Uploaded</th>
              </tr>
            </thead>
            <tbody>
              {tickets.map((t) => (
                <tr key={t.ticket_id}>
                  <td>
                    <button
                      type="button"
                      className="secondary"
                      aria-pressed={selectedId === t.ticket_id}
                      onClick={() => selectRequest(t.ticket_id, t.status === "done" ? "final" : "analysis")}
                    >
                      {t.metadata?.client_name || t.original_filename}
                    </button>
                    {t.original_filename.startsWith("presentation-example-") && <span className="badge">Course sample</span>}
                  </td>
                  <td>
                    <span className="badge">{t.status.replace(/_/g, " ")}</span>
                  </td>
                  <td>
                    {t.processing_state === "failed"
                      ? "Needs attention"
                      : t.stage}
                  </td>
                  <td>{new Date(t.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="actions">
          <button
            className="secondary"
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - 30))}
          >
            Previous
          </button>
          <span>Page {offset / 30 + 1}</span>
          <button
            className="secondary"
            disabled={tickets.length < 30}
            onClick={() => setOffset(offset + 30)}
          >
            Next
          </button>
        </div>
      </section>
      <details className={styles.inbox} open={Boolean(approvalTicketId)}>
        <summary>Assigned approvals · review work from your team</summary>
        <ApprovalInbox onSelect={(id) => selectRequest(id, "review", true)} />
      </details>
      {(selectedId || approvalTicketId) && <nav ref={workflow} className={styles.stages} aria-label="Proposal workflow">
        {views.map((stage, index) => <button key={stage.id} type="button" className={view === stage.id ? styles.current : "secondary"} aria-current={view === stage.id ? "step" : undefined} onClick={() => changeView(stage.id)}><span>{index + 1}</span>{stage.label}</button>)}
      </nav>}
      {selectedId && !selected && !error && <p role="status">Loading selected request…</p>}
      {selected && (
        <section className="panel" aria-label="RFP ticket details">
          <h2>
            {selected.metadata?.client_name || selected.original_filename}
          </h2>
          {selected.original_filename.startsWith("presentation-example-") && <p className="message">Course sample · demonstration workflow using the configured AI provider and demo department reviewers.</p>}
          <details><summary>Request reference</summary><p>{selected.ticket_id}</p></details>
          <p role="status">
            <strong>{selected.status.replace(/_/g, " ")}</strong> ·{" "}
            {selected.stage}
          </p>
          {selected.status !== "discarded" && <div className={styles.nextAction}>
            <span><strong>Next action</strong><br />{selected.status === "done" ? "Open or download the approved proposal." : selected.status === "waiting_for_approval" || selected.proposal?.handoff?.ready_for_part3 ? "Review the current department versions and their decisions." : selected.proposal ? "Follow draft progress, quality checks and saved revisions." : selected.status === "intake_complete" ? "Prepare department drafts from the extracted requirements." : "Follow the request analysis. Processing continues in the background."}</span>
            <button type="button" className="secondary" onClick={() => changeView(selected.status === "done" ? "final" : selected.status === "waiting_for_approval" || selected.proposal?.handoff?.ready_for_part3 ? "review" : selected.proposal || selected.status === "intake_complete" ? "drafts" : "analysis")}>Continue</button>
          </div>}
          {(selected.error_message || selected.stalled) && (
            <div className="message error" role="alert">
              <p>
                {selected.error_message ||
                  "Processing has not reported progress recently. The worker may have stopped."}
              </p>
              {selected.can_retry && (
                <button disabled={retrying} onClick={() => void retry()}>
                  {retrying ? "Scheduling…" : "Retry saved request"}
                </button>
              )}
              {!selected.can_retry &&
                selected.processing_state === "failed" && (
                  <p>
                    Contact the TrackFlow team if the retry limit has been
                    reached.
                  </p>
                )}
            </div>
          )}
          {(view === "request" || view === "analysis") && <>
          {view === "request" && <p>Source document: <strong>{selected.original_filename}</strong>. Uploaded {new Date(selected.created_at).toLocaleString()}. Analysis and drafts retain source evidence from this PDF.</p>}
          {selected.classification_reason && (
            <p>
              <strong>Document assessment:</strong>{" "}
              {selected.classification_reason}
            </p>
          )}
          {selected.status === "discarded" && (
            <p>
              This document was not a client request for a TrackFlow proposal.
              No department analysis was performed.
            </p>
          )}
          {selected.metadata && (
            <>
              <h3>Customer request</h3>
              <dl>
                <dt>Country / proposal currency</dt>
                <dd>
                  {field(selected.metadata.client_country)} /{" "}
                  {field(selected.metadata.currency)}
                </dd>
                <dt>Monthly volume</dt>
                <dd>{field(selected.metadata.monthly_volume)}</dd>
                <dt>Deadline</dt>
                <dd>{field(selected.metadata.deadline)}</dd>
                <dt>Reference budget</dt>
                <dd>{field(selected.metadata.budget_range)}</dd>
              </dl>
              <details>
                <summary>Document complexity and source evidence</summary>
                <p>
                  Readability formulas estimate English text complexity. Token
                  counts are approximate, not a price quote. Short documents may
                  not support all formulas.
                </p>
                <pre
                  style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}
                >
                  {JSON.stringify(
                    {
                      metrics: selected.metadata.readability_metrics,
                      evidence: selected.metadata.evidence,
                    },
                    null,
                    2,
                  )}
                </pre>
              </details>
            </>
          )}
          {selected.handoff && (
            <>
              <h3>Sales summary</h3>
              <p style={{ whiteSpace: "pre-wrap" }}>
                {selected.handoff.summary}
              </p>
              {selected.handoff.conflicts.length > 0 && (
                <>
                  <h4>Needs clarification</h4>
                  <ul>
                    {selected.handoff.conflicts.map((q, i) => (
                      <li key={i}>{q}</li>
                    ))}
                  </ul>
                </>
              )}
              {selected.handoff.open_questions.length > 0 && (
                <>
                  <h4>Open questions</h4>
                  <ul>
                    {selected.handoff.open_questions.map((q, i) => (
                      <li key={i}>{q}</li>
                    ))}
                  </ul>
                </>
              )}
              <p className="message">
                {selected.status === "done" ? "The approved proposal is ready in Final proposal." : selected.proposal?.handoff?.ready_for_part3 ? "Drafting is complete. Continue to Human review for department sign-off." : selected.proposal ? "Follow Drafts for generation progress and quality checks." : "Analysis is complete. Continue to Drafts to prepare department proposals."}
              </p>
            </>
          )}

          {selected.sections.map((s) => (
            <article className="panel" key={s.department_id}>
              <h3>
                {s.department_id === "warehouse"
                  ? "Warehouse Operations"
                  : s.department_id === "lastmile"
                    ? "Last Mile and Carrier Management"
                    : "Reverse Logistics"}
              </h3>
              <p>
                <strong>Ask:</strong> {s.owner}
              </p>
              <ul>
                {s.key_aspects.map((a, i) => (
                  <li key={i}>
                    <p>{a.requirement}</p>
                    <details>
                      <summary>Source excerpt</summary>
                      <blockquote>{a.evidence}</blockquote>
                    </details>
                  </li>
                ))}
              </ul>
              {s.open_questions.length > 0 && (
                <>
                  <h4>Information needed</h4>
                  <ul>
                    {s.open_questions.map((q, i) => (
                      <li key={i}>{q}</li>
                    ))}
                  </ul>
                </>
              )}
            </article>
          ))}
          </>}
          {view === "drafts" && <ProposalReview key={selected.ticket_id} ticket={selected} onChange={setSelected} />}
          {view === "drafts" && !selected.proposal && selected.status !== "intake_complete" && <p>Drafting becomes available after request analysis completes.</p>}
        </section>
      )}
      {(view === "review" || view === "final") && (approvalTicketId || selected?.proposal?.handoff?.ready_for_part3) && (
        <ApprovalReview
          key={approvalTicketId || selected?.ticket_id}
          ticketId={approvalTicketId || selected!.ticket_id}
          view={view === "final" ? "final" : "review"}
        />
      )}
      {(view === "review" || view === "final") && selected && !selected.proposal?.handoff?.ready_for_part3 && <p className="message">Department reviews become available after draft checks finish. A final proposal requires all current sections to be approved.</p>}
      {approvalTicketId && view !== "review" && view !== "final" && <p className="message">You are viewing an assigned review. Open Human review or Final proposal. Intake and drafting are managed by the request creator.</p>}
    </section>
  );
}
