import { once } from "node:events";
import { readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { analyzerVersion, createAnalyzer } from "../../apps/public_legal_search/server/bm25.ts";

const stopwords = readFileSync(process.argv[2], "utf8");
const analyze = createAnalyzer(new Set(stopwords.split(/\r?\n/u).map((word) => word.trim())
  .filter((word) => word && !word.startsWith("#"))));

async function write(value) {
  if (!process.stdout.write(JSON.stringify(value) + "\n")) await once(process.stdout, "drain");
}

await write(analyzerVersion);
for await (const line of createInterface({ input: process.stdin, crlfDelay: Infinity })) {
  await write(analyze(JSON.parse(line)));
}
