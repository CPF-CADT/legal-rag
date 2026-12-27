import { readFileSync } from "node:fs";
import { join } from "node:path";
import { searchArticles, summarizeArticle } from "@/server/library";
import { estimateInputTokens } from "@/lib/token-estimate";

export const runtime = "nodejs";

type DeepSeekMessage = {
  choices?: { delta?: { content?: string } }[];
  usage?: { prompt_tokens?: number; completion_tokens?: number };
};
const answerPrompt = readFileSync(join(process.cwd(), "prompts", "khmer_legal_answer.txt"), "utf8");

function chatLog(stage: string, data: Record<string, unknown>) {
  if (process.env.NODE_ENV !== "production") console.info(`[legalrag chat] ${stage} ${JSON.stringify(data)}`);
}

async function deepseek(messages: { role: string; content: string }[], stream: boolean) {
  const key = process.env.SANDBASE_API_KEY ?? process.env.DEEPSEEK_API_KEY;
  if (!key) throw new Error("SANDBASE_API_KEY is not configured");
  const baseUrl = (process.env.SANDBASE_BASE_URL ?? "https://api.sandbase.ai/v1").replace(/\/$/u, "");
  return fetch(`${baseUrl}/chat/completions`, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      model: process.env.SANDBASE_MODEL ?? "deepseek/deepseek-v4.1-flash",
      messages,
      stream,
      temperature: 0.1,
      ...(stream ? { stream_options: { include_usage: true } } : {}),
    }),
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
        const queries = [original];
        send({ type: "status", text: "កំពុងស្វែងរកក្នុង BM25…" });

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
          .slice(0, 5).map(({ article }) => article);
        chatLog("bm25-retrieval", {
          elapsed_ms: Math.round(performance.now() - retrievalStarted),
          candidates: candidates.map((article, index) => ({ rank: index + 1, id: article.id, title: article.title, article: article.number })),
        });
        if (!candidates.length) {
          send({ type: "sources", sources: [], queries });
          send({ type: "token", text: "🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។ សូមបន្ថែមឈ្មោះច្បាប់ លេខមាត្រា ឬប្រធានបទច្បាប់។" });
          send({ type: "done" }); controller.close(); return;
        }

        const sources = candidates;
        send({ type: "sources", sources, queries });
        send({ type: "status", text: "កំពុងរៀបចំចម្លើយពីមាត្រាយោង…" });
        const context = sources.map((source, i) => `[${i + 1}] ${source.title} · មាត្រា ${source.number}${source.chapter ? ` · ${source.chapter}` : ""}\n${source.text}`).join("\n\n");
        const prompt = answerPrompt.replaceAll("{{", "{").replaceAll("}}", "}")
          .replace("{question}", original).replace("{context}", context);
        const answerStarted = performance.now();
        const answerResponse = await deepseek([{ role: "user", content: prompt }], true);
        if (!answerResponse.ok || !answerResponse.body) throw new Error(`Sandbase answer returned ${answerResponse.status}`);
        const reader = answerResponse.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        let streamedText = "";
        let firstTokenMs: number | undefined;
        let promptTokens: number | undefined;
        let completionTokens: number | undefined;
        const consumeLine = (line: string) => {
          if (!line.startsWith("data: ") || line === "data: [DONE]") return;
          try {
            const payload = JSON.parse(line.slice(6)) as DeepSeekMessage;
            promptTokens ??= payload.usage?.prompt_tokens;
            completionTokens ??= payload.usage?.completion_tokens;
            const text = payload.choices?.[0]?.delta?.content;
            if (!text) return;
            firstTokenMs ??= Math.round(performance.now() - answerStarted);
            streamedText += text;
            send({ type: "token", text });
          } catch { /* Ignore malformed provider events and wait for the next streamed chunk. */ }
        };
        while (true) {
          const { value, done } = await reader.read();
          buffer += decoder.decode(value, { stream: !done });
          const lines = buffer.split("\n"); buffer = lines.pop() ?? "";
          for (const line of lines) consumeLine(line);
          if (done) { if (buffer) consumeLine(buffer); break; }
        }
        if (!streamedText.trim()) {
          send({ type: "sources", sources: [], queries });
          send({ type: "token", text: "🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។ សូមបន្ថែមឈ្មោះច្បាប់ លេខមាត្រា ឬប្រធានបទច្បាប់។" });
          send({ type: "done" }); controller.close(); return;
        }
        const citedIds = [...new Set([...streamedText.matchAll(/\[(\d+)\]/gu)]
          .map((match) => Number(match[1])).filter((id) => Number.isInteger(id) && id >= 1 && id <= sources.length))];
        const usedSources = citedIds.map((id) => sources[id - 1]);
        chatLog("llm-answer", {
          elapsed_ms: Math.round(performance.now() - answerStarted),
          time_to_first_token_ms: firstTokenMs,
          prompt_tokens: promptTokens,
          completion_tokens: completionTokens,
          answer: streamedText,
          cited_sources: usedSources.map((source) => ({ id: source.id, title: source.title, article: source.number })),
          total_elapsed_ms: Math.round(performance.now() - requestStarted),
        });
        send({ type: "sources", sources: usedSources, queries });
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
