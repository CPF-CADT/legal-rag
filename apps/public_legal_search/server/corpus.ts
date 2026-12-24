import { readFileSync } from "node:fs";
import { join } from "node:path";

export type CorpusMode = "sample" | "approved" | "local";
export type Scope = "core" | "other";
export type ArticleRecord = { id: string; number: string; chapter?: string; section?: string; text: string; references?: string[] };
export type BookRecord = {
  id: string;
  title: string;
  subtitle?: string;
  category?: string;
  scope?: Scope;
  sourceUrl?: string;
  pdfUrl?: string;
  publicationDate?: string;
  articles: ArticleRecord[];
};
export type Book = {
  id: string;
  title: string;
  subtitle: string;
  category: string;
  scope: Scope;
  sourceUrl: string;
  pdfUrl: string;
  publicationDate: string;
};
export type Article = Required<ArticleRecord> & {
  bookId: string;
  title: string;
  referenceFrom?: string;
  referenceRelation?: "cited_by_main" | "cites_main";
};

export const serverDirectory = join(process.cwd(), "server");

const categoryLabels = new Map([
  ["Transportation and Infrastructure Law", "ច្បាប់ដឹកជញ្ជូន និងហេដ្ឋារចនាសម្ព័ន្ធ"],
  ["Commercial and Business Law", "ច្បាប់ពាណិជ្ជកម្ម និងធុរកិច្ច"],
  ["Financial and Tax Law", "ច្បាប់ហិរញ្ញវត្ថុ និងពន្ធដារ"],
  ["Constitutional and Administrative Law", "ច្បាប់រដ្ឋធម្មនុញ្ញ និងរដ្ឋបាល"],
  ["Land and Environmental Law", "ច្បាប់ភូមិបាល និងបរិស្ថាន"],
  ["Labor and Social Protection Law", "ច្បាប់ការងារ និងគាំពារសង្គម"],
  ["Criminal Law", "ច្បាប់ព្រហ្មទណ្ឌ"],
  ["Education, Health and Social Affairs", "អប់រំ សុខាភិបាល និងសង្គមកិច្ច"],
  ["Civil and Family Law", "ច្បាប់រដ្ឋប្បវេណី និងគ្រួសារ"],
  ["International Law and Treaties", "ច្បាប់អន្តរជាតិ និងសន្ធិសញ្ញា"],
  ["Core law", "ក្រមច្បាប់"],
]);

export function hasKhmerText(value: string) {
  return /(?=\p{Script=Khmer})\p{L}/u.test(value);
}

export function khmerCategory(value: string) {
  const category = value.trim();
  if (!category) return "";
  if (hasKhmerText(category)) return category;
  return categoryLabels.get(category) ?? "ប្រភេទផ្សេងៗ";
}

export function corpusMode(defaultMode: CorpusMode = "sample"): CorpusMode {
  const mode = process.env.LEGALRAG_PUBLIC_CORPUS ?? defaultMode;
  if (mode !== "sample" && mode !== "approved" && mode !== "local") {
    throw new Error("LEGALRAG_PUBLIC_CORPUS must be sample, approved, or local.");
  }
  return mode;
}

function sourceLink(value?: string) {
  if (!value) return "";
  try {
    const url = new URL(value);
    return (url.protocol === "https:" || url.protocol === "http:") && !url.username && !url.password
      ? url.href
      : "";
  } catch {
    return "";
  }
}

export function corpusPath(_mode?: CorpusMode) {
  return join(serverDirectory, "data");
}

export function readCorpus(mode: CorpusMode) {
  const data = readCorpusArtifact(mode, "articles.jsonl");
  const records = publicBooks(data);
  const books = new Map<string, { book: Book; entries: Article[] }>();
  const articles = new Map<string, Article>();
  const normalizedIds = new Set<string>();

  for (const record of records) {
    const { id, title, subtitle = "", category = "", scope = "other" } = record;
    if (!id || !title || books.has(id) || !record.articles?.length) {
      throw new Error("Public books must have unique IDs, titles, and articles.");
    }
    const book: Book = {
      id, title, subtitle, category: khmerCategory(category), scope,
      sourceUrl: sourceLink(record.sourceUrl),
      pdfUrl: sourceLink(record.pdfUrl),
      publicationDate: record.publicationDate?.trim() ?? "",
    };
    const entries: Article[] = [];
    for (const row of record.articles) {
      const { id: articleId, number = "", chapter = "", section = "", text } = row;
      const key = articleId?.toLowerCase();
      if (!key || normalizedIds.has(key) || typeof text !== "string" || !text.trim()) {
        throw new Error("Public articles must have unique IDs and article text.");
      }
      const article = {
        id: articleId,
        bookId: id,
        title,
        number,
        chapter: chapter.replace(/^គន្ថីទី/u, "ជំពូកទី"),
        section,
        text,
        references: Array.isArray(row.references)
          ? [...new Set(row.references.map((value) => foldArticleNumber(String(value))).filter(Boolean))]
          : extractArticleReferences(text),
      };
      articles.set(articleId, article);
      normalizedIds.add(key);
      entries.push(article);
    }
    books.set(id, { book, entries });
  }
  if (!articles.size) throw new Error("The public corpus must contain searchable articles.");
  return { data, books, articles };
}

const khmerDigits = "០១២៣៤៥៦៧៨៩";
function foldArticleNumber(value: string) {
  const folded = value.trim().replace(/[០-៩]/gu, (digit) => String(khmerDigits.indexOf(digit)));
  return /^\d+$/u.test(folded) ? String(Number(folded)) : folded;
}

function extractArticleReferences(text: string) {
  const matches = text.matchAll(/(?:មាត្រា|article)\s*(?:ទី\s*)?([0-9០-៩]+)/giu);
  return [...new Set([...matches].map(([, number]) => foldArticleNumber(number)))];
}

export function readCorpusArtifact(mode: CorpusMode, name: "articles.jsonl" | "bm25-index.json" | "article-references.json") {
  try {
    return readFileSync(join(corpusPath(mode), name), "utf8");
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== "ENOENT") throw error;
    throw new Error(`Missing ${mode} ${name}. ${corpusRebuildInstructions(mode)}`, { cause: error });
  }
}

export function corpusRebuildInstructions(_mode?: CorpusMode) {
  return "Run all cells in data-pipeline/bm25/build_bm25_index.ipynb.";
}

function* publicBooks(data: string): Generator<BookRecord> {
  for (const line of data.split(/\r?\n/u)) {
    if (line.trim()) yield JSON.parse(line);
  }
}
