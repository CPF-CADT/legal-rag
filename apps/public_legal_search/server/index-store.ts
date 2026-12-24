import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { analyzerVersion, createAnalyzer, type Posting } from "./bm25.ts";
import { corpusRebuildInstructions, readCorpusArtifact, serverDirectory, type Article, type CorpusMode } from "./corpus.ts";

const schemaVersion = 1;

type IndexManifest = {
  schemaVersion: number;
  analyzerVersion: number;
  corpusSha256: string;
  stopwordsSha256: string;
  documentCount: number;
};

export type SavedIndex = {
  manifest: IndexManifest;
  articleIds: string[];
  terms: [string, Posting[]][];
};

function sha256(value: string) {
  return createHash("sha256").update(value).digest("hex");
}

export function analyzerFor(data: string, documentCount: number) {
  const source = readFileSync(join(serverDirectory, "stopwords_km.txt"), "utf8");
  const stopwords = new Set(source.split(/\r?\n/u).map((word) => word.trim())
    .filter((word) => word && !word.startsWith("#")));
  return {
    analyze: createAnalyzer(stopwords),
    manifest: {
      schemaVersion,
      analyzerVersion,
      corpusSha256: sha256(data),
      stopwordsSha256: sha256(source),
      documentCount,
    },
  };
}

export function readIndex(mode: CorpusMode, expected: IndexManifest, articles: Map<string, Article>) {
  const saved: SavedIndex = JSON.parse(readCorpusArtifact(mode, "bm25-index.json"));
  const { manifest, articleIds, terms } = saved;
  if (!manifest || Object.keys(expected).some((key) =>
    manifest[key as keyof IndexManifest] !== expected[key as keyof IndexManifest])) {
    throw new Error(`The BM25 index is out of date. ${corpusRebuildInstructions(mode)}`);
  }
  if (!Array.isArray(articleIds) || articleIds.length !== articles.size
    || [...articles.keys()].some((id, position) => id !== articleIds[position])
    || !Array.isArray(terms) || !terms.length) {
    throw new Error("The BM25 index does not match its article IDs. Rebuild the index.");
  }
  return saved;
}

export function readReferenceIndex(
  mode: CorpusMode,
  corpusSha256: string,
  articles: Map<string, Article>,
) {
  let saved: { schemaVersion?: number; corpusSha256?: string; citedBy?: Record<string, Record<string, string[]>> } | undefined;
  try {
    saved = JSON.parse(readCorpusArtifact(mode, "article-references.json"));
  } catch {
    // Older corpora can build the reverse map once from their loaded article metadata.
  }

  const citedBy = new Map<string, Article[]>();
  if (saved?.schemaVersion === 1 && saved.corpusSha256 === corpusSha256 && saved.citedBy) {
    for (const [bookId, references] of Object.entries(saved.citedBy)) {
      for (const [number, articleIds] of Object.entries(references)) {
        const matches = articleIds
          .map((id) => articles.get(id))
          .filter((article): article is Article => article?.bookId === bookId);
        if (matches.length) citedBy.set(`${bookId}\0${number}`, matches);
      }
    }
    return citedBy;
  }

  for (const article of articles.values()) {
    for (const reference of article.references) {
      const key = `${article.bookId}\0${articleNumberKey(reference)}`;
      const matches = citedBy.get(key);
      if (matches) matches.push(article);
      else citedBy.set(key, [article]);
    }
  }
  return citedBy;
}

function articleNumberKey(value: string) {
  const folded = value.trim().replace(/[០-៩]/gu, (digit) => String("០១២៣៤៥៦៧៨៩".indexOf(digit)));
  return /^\d+$/u.test(folded) ? String(Number(folded)) : folded;
}

