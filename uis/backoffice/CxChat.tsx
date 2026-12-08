"use client";
import { useCallback, useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { trackFlowAuthHeaders, TRACKFLOW_TOKEN_KEY } from "../../src/utils/auth-headers";
import { fetchJson } from "../../src/utils/api-errors";
import { reconnectDelay } from "../../src/utils/realtime";
import styles from "./CxChat.module.css";

type Message = { message_id: string; role: "user" | "assistant"; text: string; status: string; sequence: number };
type Snapshot = { session_id: string; status: string; generation_id: string | null; messages: Message[] };
const KEY = "trackflow_cx_session";
function sessionKey(token: string | null) {
  try { return KEY + ":" + JSON.parse(atob((token?.split(".")[1] ?? "").replace(/-/g, "+").replace(/_/g, "/"))).user_uuid; }
  catch { return KEY + ":anonymous"; }
}

export default function CxChat() {
  const [session, setSession] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [connection, setConnection] = useState("Connecting…");
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [input, setInput] = useState("");
  const [error, setError] = useState("");
  const [revision, setRevision] = useState(0);
  const socket = useRef<WebSocket | null>(null);
  const end = useRef<HTMLDivElement>(null);
  const activeGeneration = useRef<string | null>(null);
  const creating = useRef<Promise<{ session_id: string }> | null>(null);
  useEffect(() => {
    const transcript = end.current?.parentElement;
    if (transcript) transcript.scrollTop = transcript.scrollHeight;
  }, [messages]);

  useEffect(() => {
    let stopped = false, timer: ReturnType<typeof setTimeout> | undefined, attempt = 0;
    let ws: WebSocket | null = null;
    const token = window.localStorage.getItem(TRACKFLOW_TOKEN_KEY);
    const storageKey = sessionKey(token);
    async function connect() {
      setReady(false);
      try {
        if (!token) { setConnection("Sign in to use CX chat."); return; }
        const requested = new URL(window.location.href).searchParams.get("session");
        let identifier = requested && /^[0-9a-f-]{36}$/i.test(requested) ? requested : window.sessionStorage.getItem(storageKey);
        if (!identifier) {
          creating.current ??= fetchJson<{ session_id: string }>("/api/backend/agent/chats", {
            method: "POST", headers: trackFlowAuthHeaders(),
          }).finally(() => { creating.current = null; });
          identifier = (await creating.current).session_id;
          window.sessionStorage.setItem(storageKey, identifier);
        }
        if (stopped) return;
        setSession(identifier);
        const address = new URL(window.location.href); address.searchParams.set("session", identifier);
        window.history.replaceState(null, "", address);
        const url = new URL("/api/backend/agent/chats/" + encodeURIComponent(identifier) + "/ws", window.location.href);
        url.protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        ws = new WebSocket(url); socket.current = ws;
        const current = ws;
        ws.onopen = () => {
          if (stopped) { current.close(); return; }
          current.send(JSON.stringify({ event: "authenticate", data: { token } }));
          setConnection("Restoring conversation…");
        };
        ws.onmessage = event => {
          if (stopped) return;
          try {
            const message = JSON.parse(event.data), data = message.data;
            if (data.session_id && data.session_id !== identifier) return;
            switch (message.event) {
              case "session_snapshot": {
                const snapshot = data as Snapshot;
                setMessages(snapshot.messages); activeGeneration.current = snapshot.generation_id;
                setBusy(Boolean(snapshot.generation_id)); setReady(true); setConnection("Connected");
                setError(""); attempt = 0; break;
              }
              case "generation_started":
                activeGeneration.current = data.generation_id; setBusy(true); setError("");
                setMessages(previous => {
                  const next: Message[] = [...previous];
                  if (!next.some(m => m.message_id === data.user_message_id)) next.push({ message_id: data.user_message_id, role: "user", text: data.text, status: "completed", sequence: 0 });
                  if (!next.some(m => m.message_id === data.message_id)) next.push({ message_id: data.message_id, role: "assistant", text: "", status: "streaming", sequence: 0 });
                  return next;
                });
                break;
              case "token_chunk":
                if (activeGeneration.current !== data.generation_id) break;
                setMessages(previous => previous.map(m => m.message_id === data.message_id && data.sequence > m.sequence
                  ? { ...m, text: m.text + data.token, sequence: data.sequence } : m));
                break;
              case "message_replaced":
                setMessages(previous => previous.map(m => m.message_id === data.message_id ? { ...m, text: data.text } : m)); break;
              case "generation_interrupted":
              case "generation_completed":
                setMessages(previous => previous.map(m => m.message_id === data.message_id ? { ...m, status: data.status } : m));
                if (activeGeneration.current === data.generation_id) { activeGeneration.current = null; setBusy(false); }
                break;
              case "chat_error": setError(data.message); break;
              case "resync_required": current.close(); break;
            }
          } catch { setError("An invalid chat event was received. Reconnect to restore your conversation."); }
        };
        ws.onclose = event => {
          if (stopped) return;
          setReady(false);
          if ([4401, 4403].includes(event.code)) { setConnection("Sign in again to reconnect."); return; }
          if (event.code === 4404) {
            window.sessionStorage.removeItem(storageKey); setConnection("The saved conversation is unavailable.");
            setError("Choose New conversation to start again."); return;
          }
          setConnection("Disconnected — reconnecting…");
          timer = setTimeout(() => void connect(), reconnectDelay(attempt++));
        };
        ws.onerror = () => setConnection("Connection interrupted…");
      } catch { if (!stopped) { setConnection("Chat unavailable — retrying…"); timer = setTimeout(() => void connect(), reconnectDelay(attempt++)); } }
    }
    void connect();
    return () => { stopped = true; clearTimeout(timer); ws?.close(); socket.current = null; };
  }, [revision]);

  const send = useCallback((event: string, text = "") => {
    if (!ready || socket.current?.readyState !== WebSocket.OPEN) return;
    socket.current.send(JSON.stringify({ event, data: { session_id: session, ...(event === "user_message" ? { text } : { new_input: text }) } }));
  }, [session, ready]);
  function submit(event: FormEvent) {
    event.preventDefault(); if (!input.trim() || !ready) return;
    send(busy ? "interrupt_requested" : "user_message", input.trim()); setInput("");
  }
  function newChat() {
    if (busy) return;
    const token = window.localStorage.getItem(TRACKFLOW_TOKEN_KEY);
    window.sessionStorage.removeItem(sessionKey(token));
    const address = new URL(window.location.href); address.searchParams.delete("session"); window.history.replaceState(null, "", address);
    setMessages([]); setRevision(v => v + 1);
  }
  return <section className={styles.chat}>
    <header className={styles.heading}><div><span className="badge green">Customer Experience</span>
      <h1>First-line CX chat</h1><p>Ask about TrackFlow tracking, returns and logistics policies in the United States and Spain.</p></div>
      <button onClick={newChat} disabled={busy}>New conversation</button></header>
    <p role="status">{connection}{busy ? " · Preparing a checked response…" : ""}</p>
    <p className={styles.notice}>You’re using the staff workspace. Chat cannot approve returns or access customer orders without verified permissions. Responses pass safety checks before appearing.</p>
    {error && <p role="alert" className={styles.error}>{error}</p>}
    <div className={styles.messages} aria-label="Conversation" role="log" aria-live="polite" aria-relevant="additions text">
      {!messages.length && <p>Try “What is TrackFlow’s returns policy in Spain?”</p>}
      {messages.map(m => <article key={m.message_id} className={m.role === "user" ? styles.user : styles.assistant}>
        <strong>{m.role === "user" ? "You" : "TrackFlow CX"}</strong>
        <p>{m.text || (m.status === "streaming" ? "Checking sources and preparing a response…" : "No text was generated.")}</p>
        {m.status !== "completed" && <small>{m.status === "streaming" ? "Responding" : m.status === "interrupted" ? "Interrupted — partial response" : "Reply did not finish"}</small>}
      </article>)}<div ref={end} />
    </div>
    <form onSubmit={submit} className={styles.composer}>
      <label htmlFor="cx-message">{busy ? "Redirect the current response" : "Your message"}</label>
      <textarea id="cx-message" value={input} onChange={e => setInput(e.target.value)} maxLength={2000} rows={3} placeholder={busy ? "Wait, I meant to ask about…" : "Ask a TrackFlow support question…"} disabled={!ready} />
      <div><small>{input.length}/2000</small><button type="submit" disabled={!ready || !input.trim()}>{busy ? "Stop and send" : "Send message"}</button>
      {busy && <button type="button" disabled={!ready} onClick={() => send("interrupt_requested")}>Stop response</button>}</div>
    </form>
  </section>;
}
