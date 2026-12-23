import type { NextConfig } from "next";

export default function config(): NextConfig {
  return {
    outputFileTracingRoot: process.cwd(),
    outputFileTracingIncludes: {
      "/*": [
        "./server/data/articles.jsonl",
        "./server/data/bm25-index.json",
        "./server/stopwords_km.txt",
      ],
    },
  };
}
