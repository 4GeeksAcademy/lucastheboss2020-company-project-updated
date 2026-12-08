import { trackFlowAuthHeaders } from "./auth-headers";

export type ServerEvent = { event: string; data: string; id?: string };
/** Incremental SSE parser: delimiters and UTF-8 characters may cross reads. */
export class EventParser {
  private pending = "";
  push(text: string): ServerEvent[] {
    this.pending += text;
    const events: ServerEvent[] = [];
    for (;;) {
      const boundary = /\r?\n\r?\n/.exec(this.pending);
      if (!boundary) break;
      const block = this.pending.slice(0, boundary.index);
      this.pending = this.pending.slice(boundary.index + boundary[0].length);
      let event = "message", id: string | undefined;
      const data: string[] = [];
      for (const line of block.split(/\r?\n/)) {
        const split = line.indexOf(":");
        const key = split < 0 ? line : line.slice(0, split);
        const value = split < 0 ? "" : line.slice(split + 1).replace(/^ /, "");
        if (key === "event") event = value;
        if (key === "id") id = value;
        if (key === "data") data.push(value);
      }
      if (data.length) events.push({ event, id, data: data.join("\n") });
    }
    if (this.pending.length > 65536) throw new Error("Notification frame is too large.");
    return events;
  }
}

export const reconnectDelay = (attempt: number) => Math.min(30000, 1000 * 2 ** Math.min(attempt, 5)) + Math.random() * 400;

export async function watchRfpEvents(signal: AbortSignal, receive: (event: ServerEvent) => Promise<void>, state: (message: string) => void) {
  let cursor: string | undefined, failures = 0;
  while (!signal.aborted) {
    let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;
    try {
      state(failures ? "Reconnecting…" : "Connecting…");
      const response = await fetch("/api/backend/rfp/events" + (cursor ? "?after=" + encodeURIComponent(cursor) : ""), {
        headers: { ...trackFlowAuthHeaders(), Accept: "text/event-stream" }, cache: "no-store", signal,
      });
      if ([401, 403].includes(response.status)) { state("Sign in again for live notifications."); return; }
      if (response.status === 409) { cursor = undefined; throw new Error("Reconcile cursor"); }
      if (!response.ok || !response.body || !response.headers.get("content-type")?.includes("text/event-stream")) throw new Error("Stream unavailable");
      reader = response.body.getReader();
      const parser = new EventParser(), decoder = new TextDecoder();
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        for (const event of parser.push(decoder.decode(value, { stream: true }))) {
          if (event.event === "auth_expired") { state("Sign in again for live notifications."); return; }
          if (event.event === "stream_ready") {
            const ready = JSON.parse(event.data) as { cursor: number };
            cursor ??= String(ready.cursor); state("Live notifications connected");
            // Reconcile once per connection, including the initial load/subscribe race.
            await receive(event);
          } else await receive(event);
          if (event.id) cursor = event.id;
          failures = 0;
        }
      }
      throw new Error("Stream ended");
    } catch {
      if (signal.aborted) return;
      state("Connection interrupted — retrying…");
      await new Promise<void>(resolve => {
        const finish = () => { clearTimeout(timer); signal.removeEventListener("abort", finish); resolve(); };
        const timer = setTimeout(finish, reconnectDelay(failures++));
        signal.addEventListener("abort", finish, { once: true });
      });
    } finally { await reader?.cancel().catch(() => {}); }
  }
}
