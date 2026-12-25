"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { estimateInputTokens } from "@/lib/token-estimate";

type Source = { id: string; title: string; number: string; chapter: string; text: string };
type Turn = { question: string; answer: string; sources: Source[]; claims?: { text: string; source_id: number }[]; queries?: string[]; complete?: boolean; responseMs?: number };

function MarkdownAnswer({ text }: { text: string }) {
  const parts = text.split(/(\*\*[^*]+\*\*|__[^_]+__|`[^`]+`|(?<!\*)\*[^*]+\*(?!\*))/gu);
  return <>{parts.map((part, index) => {
    if ((part.startsWith("**") && part.endsWith("**")) || (part.startsWith("__") && part.endsWith("__"))) return <strong key={index}>{part.slice(2, -2)}</strong>;
    if (part.startsWith("`")) return <code key={index}>{part.slice(1, -1)}</code>;
    if (part.startsWith("*") && part.endsWith("*")) return <em key={index}>{part.slice(1, -1)}</em>;
    return <span key={index}>{part}</span>;
  })}</>;
}

export default function Chat({ initialQuestion = "" }: { initialQuestion?: string }) {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("");
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState("");
  const [storageReady, setStorageReady] = useState(false);
  const bottom = useRef<HTMLDivElement>(null);
  const formRef = useRef<HTMLFormElement>(null);
  const initialSubmitted = useRef(false);
  const initialPrompt = useRef("");
  const inputTokens = estimateInputTokens(question);

  useEffect(() => {
    if (!busy) return;
    const timer = window.setInterval(() => setElapsed((seconds) => seconds + 1), 1000);
    return () => window.clearInterval(timer);
  }, [busy]);

  useEffect(() => {
    try {
      const saved = localStorage.getItem("legal-library-chat-v1");
      if (saved) {
        const parsed: unknown = JSON.parse(saved);
        if (Array.isArray(parsed)) setTurns(parsed.slice(-30).map((turn) => {
          if (!turn || typeof turn !== "object") return turn;
          const old = turn as Turn;
          const previousAnswer = typeof old.answer === "string" ? old.answer : "";
          const citations = [...new Set([...previousAnswer.matchAll(/\[(\d+)\]/gu)].map((match) => Number(match[1])))];
          const sources = Array.isArray(old.sources)
            ? citations.length ? citations.map((rank) => old.sources[rank - 1]).filter(Boolean) : old.sources.slice(0, 5)
            : [];
          return { ...old, answer: previousAnswer, sources, complete: old.complete ?? Boolean(previousAnswer) };
        }).filter((turn): turn is Turn => Boolean(turn && typeof turn === "object" && typeof turn.question === "string" && typeof turn.answer === "string")));
      }
    } catch { /* Storage can be unavailable or contain invalid data. */ }
    setStorageReady(true);
  }, []);

  useEffect(() => {
    if (!storageReady) return;
    try { localStorage.setItem("legal-library-chat-v1", JSON.stringify(turns.slice(-30).map((turn) => ({
      ...turn, sources: turn.sources.map((source) => ({ ...source, text: source.text.slice(0, 280) })),
    })))); } catch { setError("មិនអាចរក្សាទុកប្រវត្តិជជែកក្នុង browser បានទេ។"); }
  }, [turns, storageReady]);

  useEffect(() => {
    if (!storageReady || !initialQuestion.trim() || initialSubmitted.current) return;
    initialSubmitted.current = true;
    initialPrompt.current = initialQuestion.trim();
    setQuestion(initialPrompt.current);
    window.requestAnimationFrame(() => formRef.current?.requestSubmit());
  }, [initialQuestion, storageReady]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const prompt = initialPrompt.current || question.trim();
    initialPrompt.current = "";
    if (!prompt || busy || inputTokens > 512) return;
    setQuestion(""); setBusy(true); setElapsed(0); setError(""); setStatus("កំពុងស្វែងរក…");
    setTurns((current) => [...current, { question: prompt, answer: "", sources: [], complete: false }]);
    const startedAt = performance.now();
    try {
      const response = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: prompt }) });
      if (!response.ok || !response.body) throw new Error((await response.json().catch(() => ({}))).error ?? `HTTP ${response.status}`);
      const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "";
      while (true) {
        const { value, done } = await reader.read(); buffer += value ?? "";
        const lines = buffer.split("\n"); buffer = lines.pop() ?? "";
        for (const line of lines) {
          if (!line) continue;
          const event = JSON.parse(line);
          if (event.type === "status") setStatus(event.text);
          if (event.type === "sources") setTurns((current) => current.map((turn, i) => i === current.length - 1 ? { ...turn, sources: event.sources, queries: event.queries } : turn));
          if (event.type === "token") setTurns((current) => current.map((turn, i) => i === current.length - 1 ? { ...turn, answer: turn.answer + event.text } : turn));
          if (event.type === "claim") setTurns((current) => current.map((turn, i) => i === current.length - 1 ? { ...turn, claims: [...(turn.claims ?? []), event.claim], answer: [...(turn.claims ?? []).map((claim) => claim.text), event.claim.text].join("\n\n") } : turn));
          if (event.type === "done") setTurns((current) => current.map((turn, i) => i === current.length - 1 ? { ...turn, complete: true, responseMs: performance.now() - startedAt } : turn));
          if (event.type === "error") throw new Error(event.error);
        }
        if (done) break;
        bottom.current?.scrollIntoView({ behavior: "smooth", block: "end" });
      }
    } catch (failure) { setError(failure instanceof Error ? failure.message : "សូមព្យាយាមម្ដងទៀត។"); }
    finally { setBusy(false); setStatus(""); }
  }

  return <>
    <div className="chat-heading"><a href="/" className="back">← ទៅបណ្ណាល័យ</a>{turns.length > 0 && <button className="clear-chat" type="button" onClick={() => { setTurns([]); localStorage.removeItem("legal-library-chat-v1"); }}>លុបប្រវត្តិជជែក</button>}<h1>ធីតា</h1><p>សួរសំណួរអំពីច្បាប់កម្ពុជា និងពិនិត្យមាត្រាយោងដើម។</p></div>
    <div className="chat-thread" aria-live="polite">
      {!turns.length && <div className="chat-welcome"><span className="brand-mark">⚖</span><h2>តើអ្នកចង់ស្វែងយល់អំពីច្បាប់អ្វី?</h2><p>ឧទាហរណ៍៖ តើនិយោជកត្រូវបង់ប្រាក់បំណាច់ពេលបញ្ចប់កិច្ចសន្យាដែរឬទេ?</p></div>}
      {turns.map((turn, index) => <article className="chat-turn" key={index}>
        <p className="chat-question">{turn.question}</p>
        <div className="chat-assistant-row"><span className="chat-avatar" aria-hidden="true">⚖</span><div className="chat-assistant-body">
          <div className="chat-assistant-meta"><strong>ធីតា</strong>{turn.complete && Number.isFinite(turn.responseMs) && <span>ឆ្លើយតបក្នុង {(turn.responseMs! / 1000).toFixed(1)} វិនាទី</span>}{!turn.complete && busy && index === turns.length - 1 && <span className="chat-pending">{status} · {elapsed} វិនាទី</span>}</div>
          <div className="chat-answer" lang="km" dir="auto">{turn.claims?.length ? turn.claims.length === 1
            ? <MarkdownAnswer text={turn.claims[0].text} />
            : turn.claims.map((claim, claimIndex) => <p className="chat-claim" key={claimIndex}><strong>{claimIndex + 1}.</strong> <MarkdownAnswer text={claim.text} /></p>)
            : turn.answer ? <MarkdownAnswer text={turn.answer} /> : ""}</div>
        </div></div>
        {turn.complete && turn.sources.length > 0 && <details className="chat-sources"><summary>មាត្រាយោង ({turn.sources.length})</summary><div>{turn.sources.map((source, i) => <a key={source.id} href={`/articles/${encodeURIComponent(source.id)}`}><strong>[{i + 1}] {source.title} · មាត្រា {source.number}</strong><span>{source.text.slice(0, 220)}…</span></a>)}</div></details>}
      </article>)}
      {error && <p className="chat-error" role="alert">{error}</p>}
      <div ref={bottom} />
    </div>
    <form ref={formRef} className="chat-composer" onSubmit={submit}><textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="សរសេរសំណួររបស់អ្នក…" aria-label="សំណួរ" rows={2} disabled={busy} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); event.currentTarget.form?.requestSubmit(); } }} /><button className="button primary" disabled={busy || !question.trim() || inputTokens > 512}>{busy ? "កំពុងឆ្លើយ…" : "សួរ ↗"}</button><small className={inputTokens > 512 ? "token-count over" : "token-count"}>{`ប្រហែល ${inputTokens} / 512 tokens · Enter ដើម្បីផ្ញើ · Shift+Enter ដើម្បីចុះបន្ទាត់`}</small></form>
  </>;
}
