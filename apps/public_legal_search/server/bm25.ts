import type { Article } from "./corpus.ts";

export type Analyzer = (value: string) => string[];
export type Posting = [position: number, weight: number];
export const analyzerVersion = 1;

const khmerWords = new Intl.Segmenter("km", { granularity: "word" });
const spellingVariants = new Map([
  ["សំលៀកបំពាក់", "សម្លៀកបំពាក់"],
  ["ចំរៀង", "ចម្រៀង"],
  ["ជ័យជម្នះ", "ជ័យជំនះ"],
]);

export function foldDigits(text: string) {
  return text.replace(/[០-៩]/gu, (digit) => String(digit.charCodeAt(0) - 0x17e0));
}

export function createAnalyzer(stopwords: ReadonlySet<string>): Analyzer {
  return (value) => {
    let text = value.normalize("NFC").replace(/[\u200b-\u200d\ufeff]/gu, "");
    for (const [source, target] of spellingVariants) {
      text = text.replaceAll(source, target);
    }
    text = foldDigits(text).toLowerCase()
      .replace(/(?<=[\p{L}\p{M}])(?=[0-9])|(?<=[0-9])(?=[\p{L}\p{M}])/gu, " ")
      .replace(/[\p{P}\p{S}]/gu, " ");

    const tokens: string[] = [];
    for (const [run] of text.matchAll(/[\p{Script=Khmer}\p{M}]+|[^\p{Script=Khmer}\p{M}\s]+/gu)) {
      if (/\p{Script=Khmer}/u.test(run)) {
        for (const { segment, isWordLike } of khmerWords.segment(run)) {
          if (isWordLike && !stopwords.has(segment)) tokens.push(segment);
        }
      } else if (!stopwords.has(run)) {
        tokens.push(run);
      }
    }
    return tokens;
  };
}

const DEFAULT_RERANK_POOL = 50;
const MAX_SEARCH_RESULTS = 100;
const PROXIMITY_WINDOW = 25;

function minimumSpan(docTokens: string[], querySet: ReadonlySet<string>): number {
  const counts = new Map<string, number>();
  let matched = 0;
  let left = 0;
  let best = Number.POSITIVE_INFINITY;

  for (let right = 0; right < docTokens.length; right += 1) {
    const token = docTokens[right];
    if (!querySet.has(token)) continue;
    const prev = counts.get(token) ?? 0;
    counts.set(token, prev + 1);
    if (prev === 0) matched += 1;

    while (matched === querySet.size) {
      best = Math.min(best, right - left + 1);
      const leftToken = docTokens[left];
      if (querySet.has(leftToken)) {
        const nextCount = (counts.get(leftToken) ?? 1) - 1;
        counts.set(leftToken, nextCount);
        if (nextCount === 0) matched -= 1;
      }
      left += 1;
    }
  }
  return best;
}

function topScored(scores: Map<number, number>, limit: number): [number, number][] {
  const heap: [number, number][] = [];
  const isWorse = (left: [number, number], right: [number, number]) =>
    left[1] < right[1] || (left[1] === right[1] && left[0] > right[0]);

  const siftUp = (start: number) => {
    let index = start;
    while (index > 0) {
      const parent = Math.floor((index - 1) / 2);
      if (!isWorse(heap[index], heap[parent])) break;
      [heap[index], heap[parent]] = [heap[parent], heap[index]];
      index = parent;
    }
  };

  const siftDown = (start: number) => {
    let index = start;
    while (true) {
      const left = index * 2 + 1;
      const right = left + 1;
      let worst = index;
      if (left < heap.length && isWorse(heap[left], heap[worst])) worst = left;
      if (right < heap.length && isWorse(heap[right], heap[worst])) worst = right;
      if (worst === index) break;
      [heap[index], heap[worst]] = [heap[worst], heap[index]];
      index = worst;
    }
  };

  for (const entry of scores) {
    if (heap.length < limit) {
      heap.push(entry);
      siftUp(heap.length - 1);
    } else if (isWorse(heap[0], entry)) {
      heap[0] = entry;
      siftDown(0);
    }
  }
  return heap.sort(([left, a], [right, b]) => b - a || left - right);
}

function rerankScore(
  article: Article,
  bm25: number,
  maxBm25: number,
  matchedCount: number,
  uniqueTokens: string[],
  queryBigrams: string[],
  analyze: Analyzer,
): number {
  const normBm25 = maxBm25 > 0 ? bm25 / maxBm25 : 0;
  const coverage = uniqueTokens.length > 0 ? matchedCount / uniqueTokens.length : 0;

  const docTokens = analyze(article.text);
  let bigramScore = 0;
  if (queryBigrams.length > 0 && docTokens.length > 1) {
    const docBigrams = new Set<string>();
    for (let i = 0; i < docTokens.length - 1; i += 1) {
      docBigrams.add(`${docTokens[i]}\0${docTokens[i + 1]}`);
    }
    let bigramHits = 0;
    for (const bg of queryBigrams) {
      if (docBigrams.has(bg)) bigramHits += 1;
    }
    bigramScore = bigramHits / queryBigrams.length;
  }

  let proximityScore = 0;
  if (matchedCount >= 2) {
    const docTokenSet = new Set(docTokens);
    const matchedQuerySet = new Set(uniqueTokens.filter((t) => docTokenSet.has(t)));
    if (matchedQuerySet.size >= 2) {
      const span = minimumSpan(docTokens, matchedQuerySet);
      if (Number.isFinite(span)) {
        proximityScore = Math.min(1, PROXIMITY_WINDOW / Math.max(span, matchedQuerySet.size));
      }
    }
  }

  const headingTokens = new Set(analyze(`${article.title} ${article.chapter}`));
  let headingHits = 0;
  for (const term of uniqueTokens) {
    if (headingTokens.has(term)) headingHits += 1;
  }
  const headingScore = uniqueTokens.length > 0 ? headingHits / uniqueTokens.length : 0;

  return 0.45 * normBm25 + 0.30 * coverage + 0.15 * bigramScore + 0.07 * proximityScore + 0.03 * headingScore;
}

export function createRanker(articles: Article[], terms: [string, Posting[]][], analyze?: Analyzer) {
  const postings = new Map(terms);
  return (tokens: string[], rerankLimit = DEFAULT_RERANK_POOL) => {
    const scores = new Map<number, number>();
    const matchedTerms = new Map<number, Set<string>>();
    for (const term of tokens) {
      for (const [position, weight] of postings.get(term) ?? []) {
        scores.set(position, (scores.get(position) ?? 0) + weight);
        let seen = matchedTerms.get(position);
        if (!seen) {
          seen = new Set();
          matchedTerms.set(position, seen);
        }
        seen.add(term);
      }
    }

    const stage1 = topScored(scores, MAX_SEARCH_RESULTS);
    const uniqueTokens = [...new Set(tokens)];
    if (!analyze || stage1.length <= 1 || uniqueTokens.length <= 1) {
      return stage1.map(([position]) => articles[position]);
    }

    const queryBigrams: string[] = [];
    for (let i = 0; i < tokens.length - 1; i += 1) {
      queryBigrams.push(`${tokens[i]}\0${tokens[i + 1]}`);
    }

    const poolSize = Math.max(DEFAULT_RERANK_POOL, Math.min(rerankLimit, stage1.length));
    const maxBm25 = stage1[0][1];
    const head = stage1.slice(0, poolSize).map(([position, bm25]) => ({
      position,
      bm25,
      score: rerankScore(
        articles[position],
        bm25,
        maxBm25,
        matchedTerms.get(position)?.size ?? 0,
        uniqueTokens,
        queryBigrams,
        analyze,
      ),
    }));

    head.sort((a, b) => b.score - a.score || b.bm25 - a.bm25 || a.position - b.position);
    const tail = stage1.slice(poolSize).map(([position]) => articles[position]);
    return [...head.map(({ position }) => articles[position]), ...tail];
  };
}
