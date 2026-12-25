import { readFileSync } from "node:fs";
import { join } from "node:path";
import { searchArticles, summarizeArticle } from "@/server/library";
import { estimateInputTokens } from "@/lib/token-estimate";

export const runtime = "nodejs";

type DeepSeekMessage = { choices?: { delta?: { content?: string }; message?: { content?: string } }[] };
type AnswerClaim = { text: string; source_id: number };
const answerPrompt = readFileSync(join(process.cwd(), "prompts", "khmer_legal_answer.txt"), "utf8");

function chatLog(stage: string, data: Record<string, unknown>) {
  if (process.env.NODE_ENV !== "production") console.info(`[legalrag chat] ${stage} ${JSON.stringify(data)}`);
}

function completeClaims(raw: string, previousCursor: number) {
  let cursor = previousCursor;
  if (cursor < 0) {
    const prefix = /^\s*(?:```(?:json)?\s*)?\{\s*"claims"\s*:\s*\[/u.exec(raw);
    if (!prefix) return { cursor, claims: [] as unknown[] };
    cursor = prefix[0].length;
  }
  const claims: unknown[] = [];
  while (cursor < raw.length) {
    while (cursor < raw.length && /[\s,]/u.test(raw[cursor])) cursor += 1;
    if (raw[cursor] !== "{") break;
    const start = cursor;
    let depth = 0;
    let inString = false;
    let escaped = false;
    let end = -1;
    for (; cursor < raw.length; cursor += 1) {
      const char = raw[cursor];
      if (inString) {
        if (escaped) escaped = false;
        else if (char === "\\") escaped = true;
        else if (char === '"') inString = false;
        continue;
      }
      if (char === '"') inString = true;
      else if (char === "{") depth += 1;
      else if (char === "}" && --depth === 0) { end = cursor + 1; break; }
    }
    if (end < 0) { cursor = start; break; }
    try { claims.push(JSON.parse(raw.slice(start, end))); } catch { break; }
    cursor = end;
  }
  return { cursor, claims };
}

function validClaim(value: unknown, sourceCount: number): value is AnswerClaim {
  if (!value || typeof value !== "object") return false;
  const claim = value as { text?: unknown; source_id?: unknown };
  return typeof claim.text === "string" && Boolean(claim.text.trim()) && typeof claim.source_id === "number"
    && Number.isInteger(claim.source_id) && claim.source_id >= 1 && claim.source_id <= sourceCount;
}

async function deepseek(messages: { role: string; content: string }[], stream: boolean) {
  const key = process.env.SANDBASE_API_KEY ?? process.env.DEEPSEEK_API_KEY;
  if (!key) throw new Error("SANDBASE_API_KEY is not configured");
  const baseUrl = (process.env.SANDBASE_BASE_URL ?? "https://api.sandbase.ai/v1").replace(/\/$/u, "");
  return fetch(`${baseUrl}/chat/completions`, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ model: process.env.SANDBASE_MODEL ?? "deepseek/deepseek-v4.1-flash:free", messages, stream, temperature: 0.1 }),
    signal: AbortSignal.timeout(Math.max(1_000, Number(process.env.SANDBASE_TIMEOUT_MS) || 90_000)),
  });
}

export async function POST(request: Request) {
  let question: unknown;
  try { ({ question } = await request.json()); } catch { return Response.json({ error: "Invalid request." }, { status: 400 }); }
  if (typeof question !== "string" || !question.trim()) {
    return Response.json({ error: "Enter a question first." }, { status: 400 });
  }
  if (estimateInputTokens(question) > 512) return Response.json({ error: "សំណួរវែងជាងកម្រិតប៉ាន់ស្មាន ៥១២ tokens។ សូមកាត់បន្ថយអត្ថបទ។" }, { status: 413 });

  const original = question.trim();
  const requestStarted = performance.now();
  chatLog("request", { question: original, estimated_input_tokens: estimateInputTokens(original) });
  const encoder = new TextEncoder();
  const stream = new ReadableStream<Uint8Array>({
    async start(controller) {
      const send = (event: object) => controller.enqueue(encoder.encode(`${JSON.stringify(event)}\n`));
      try {
        const expansionEnabled = !["false", "0", "off"].includes((process.env.SANDBASE_QUERY_EXPANSION ?? "true").trim().toLowerCase());
        let queries = [original];
        const expansionStarted = performance.now();
        if (expansionEnabled) {
          send({ type: "status", text: "កំពុងពង្រីកពាក្យស្វែងរក…" });
          try {
            const expanded = await deepseek([
              { role: "system", content: "You improve retrieval queries for a Cambodian legal BM25 index. Return JSON only: {\"queries\":[...]} with the original meaning preserved, 2-4 concise Khmer or English legal search queries. Keep article numbers, names, and dates exact. Never answer the legal question." },
              { role: "user", content: original },
            ], false);
            if (expanded.ok) {
              const data = await expanded.json() as DeepSeekMessage;
              const raw = data.choices?.[0]?.message?.content ?? "";
              const parsed = JSON.parse(raw.replace(/^```(?:json)?\s*|\s*```$/gu, "")) as { queries?: unknown };
              if (Array.isArray(parsed.queries)) queries = [original, ...parsed.queries.filter((q): q is string => typeof q === "string" && Boolean(q.trim())).slice(0, 3)];
            }
          } catch { /* Continue with the original BM25 query if expansion is unavailable. */ }
        } else {
          send({ type: "status", text: "កំពុងស្វែងរកក្នុង BM25…" });
        }
        chatLog("query-expansion", { enabled: expansionEnabled, queries, elapsed_ms: Math.round(performance.now() - expansionStarted) });

        const retrievalStarted = performance.now();
        const fused = new Map<string, { article: ReturnType<typeof summarizeArticle>; score: number; firstSeen: number }>();
        let seenOrder = 0;
        for (const query of [...new Set(queries)]) {
          const results = searchArticles(query, 10).slice(0, 10);
          results.forEach((article, rank) => {
            const previous = fused.get(article.id);
            const score = 1 / (60 + rank + 1);
            if (previous) previous.score += score;
            else fused.set(article.id, { article: summarizeArticle(article), score, firstSeen: seenOrder++ });
          });
        }
        const candidates = [...fused.values()].sort((a, b) => b.score - a.score || a.firstSeen - b.firstSeen)
          .slice(0, 10).map(({ article }) => article);
        chatLog("bm25-retrieval", {
          elapsed_ms: Math.round(performance.now() - retrievalStarted),
          candidates: candidates.map((article, index) => ({ rank: index + 1, id: article.id, title: article.title, article: article.number })),
        });
        if (!candidates.length) {
          send({ type: "sources", sources: [], queries });
          send({ type: "token", text: "🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។ សូមបន្ថែមឈ្មោះច្បាប់ លេខមាត្រា ឬប្រធានបទច្បាប់។" });
          send({ type: "done" }); controller.close(); return;
        }

        send({ type: "status", text: "កំពុងជ្រើសរើសមាត្រាដែលឆ្លើយសំណួរដោយផ្ទាល់…" });
        const selectionStarted = performance.now();
        const selectionResponse = await deepseek([
          { role: "system", content: "Choose the fewest excerpts that together support a complete answer, up to 5. Include direct definition or elements and, for offense-classification questions, the applicable ordinary penalty and any relevant aggravated penalty or condition when those are present in the candidate excerpts. If the question specifies a law or year, prioritize that exact law/version. Exclude unrelated excerpts. If no excerpt directly answers it, return an empty list. Return JSON only: {\"source_ids\":[1,2]}." },
          { role: "user", content: `Question:\n${original}\n\nCandidate excerpts:\n${candidates.map((source, i) => `[${i + 1}] ${source.title} · មាត្រា ${source.number}\n${source.text.slice(0, 900)}`).join("\n\n")}` },
        ], false);
        if (!selectionResponse.ok) throw new Error(`Sandbase source selection returned ${selectionResponse.status}`);
        const selectionData = await selectionResponse.json() as DeepSeekMessage;
        const selectionRaw = (selectionData.choices?.[0]?.message?.content ?? "").replace(/^```(?:json)?\s*|\s*```$/gu, "");
        let selectedIds: number[] = [];
        try {
          const selection = JSON.parse(selectionRaw) as { source_ids?: unknown };
          if (Array.isArray(selection.source_ids)) {
            selectedIds = [...new Set(selection.source_ids.filter((id): id is number => typeof id === "number" && Number.isInteger(id) && id >= 1 && id <= candidates.length))].slice(0, 5);
          }
        } catch { /* Treat malformed selection as no directly supported answer. */ }
        const sources = selectedIds.map((id) => candidates[id - 1]);
        chatLog("source-selection", {
          elapsed_ms: Math.round(performance.now() - selectionStarted),
          selected: sources.map((source) => ({ id: source.id, title: source.title, article: source.number })),
        });
        if (!sources.length) {
          send({ type: "sources", sources: [], queries });
          send({ type: "token", text: "🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។ សូមបន្ថែមឈ្មោះច្បាប់ លេខមាត្រា ឬប្រធានបទច្បាប់។" });
          send({ type: "done" }); controller.close(); return;
        }

        send({ type: "status", text: "កំពុងរៀបចំចម្លើយពីមាត្រាដែលបានជ្រើស…" });
        const context = sources.map((source, i) => `[${i + 1}] ${source.title} · មាត្រា ${source.number}${source.chapter ? ` · ${source.chapter}` : ""}\n${source.text}`).join("\n\n");
        const prompt = answerPrompt.replaceAll("{{", "{").replaceAll("}}", "}")
          .replace("{question}", original).replace("{context}", context);
        const answerStarted = performance.now();
        const answerResponse = await deepseek([{ role: "user", content: prompt }], true);
        if (!answerResponse.ok || !answerResponse.body) throw new Error(`Sandbase answer returned ${answerResponse.status}`);
        const reader = answerResponse.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        let rawAnswer = "";
        let scanCursor = -1;
        const claims: AnswerClaim[] = [];
        const consumeLine = (line: string) => {
          if (!line.startsWith("data: ") || line === "data: [DONE]") return;
          try {
            const payload = JSON.parse(line.slice(6)) as DeepSeekMessage;
            const text = payload.choices?.[0]?.delta?.content;
            if (!text) return;
            rawAnswer += text;
            const result = completeClaims(rawAnswer, scanCursor);
            scanCursor = result.cursor;
            for (const value of result.claims) {
              if (!validClaim(value, sources.length) || claims.length >= 5) continue;
              claims.push(value);
              send({ type: "claim", claim: value });
            }
          } catch { /* Ignore malformed provider events and wait for the next streamed chunk. */ }
        };
        while (true) {
          const { value, done } = await reader.read();
          buffer += decoder.decode(value, { stream: !done });
          const lines = buffer.split("\n"); buffer = lines.pop() ?? "";
          for (const line of lines) consumeLine(line);
          if (done) { if (buffer) consumeLine(buffer); break; }
        }
        if (!claims.length) {
          send({ type: "sources", sources: [], queries });
          send({ type: "token", text: "🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។ សូមបន្ថែមឈ្មោះច្បាប់ លេខមាត្រា ឬប្រធានបទច្បាប់។" });
          send({ type: "done" }); controller.close(); return;
        }
        const usedIds = [...new Set(claims.map((claim) => claim.source_id))];
        const usedSources = usedIds.map((id) => sources[id - 1]);
        const answerText = claims.length === 1
          ? claims[0].text
          : claims.map((claim, index) => `**${index + 1}.** ${claim.text}`).join("\n\n");
        chatLog("llm-answer", {
          elapsed_ms: Math.round(performance.now() - answerStarted),
          answer: answerText,
          cited_sources: usedSources.map((source) => ({ id: source.id, title: source.title, article: source.number })),
          total_elapsed_ms: Math.round(performance.now() - requestStarted),
        });
        send({ type: "sources", sources: usedSources, queries });
        send({ type: "token", text: answerText });
        send({ type: "done" }); controller.close();
      } catch (error) {
        chatLog("error", { message: error instanceof Error ? error.message : "Chat request failed.", total_elapsed_ms: Math.round(performance.now() - requestStarted) });
        send({ type: "error", error: error instanceof Error ? error.message : "Chat request failed." });
        controller.close();
      }
    },
  });
  return new Response(stream, { headers: { "Content-Type": "application/x-ndjson; charset=utf-8", "Cache-Control": "no-cache, no-transform" } });
}
