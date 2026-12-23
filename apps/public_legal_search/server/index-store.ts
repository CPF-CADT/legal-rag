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

