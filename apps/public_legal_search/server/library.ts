import "server-only";

import { createRanker, foldDigits } from "./bm25.ts";
import { corpusMode, readCorpus, type Article } from "./corpus.ts";
import { analyzerFor, readIndex } from "./index-store.ts";

const articlesPerPage = 20;
let library: ReturnType<typeof loadLibrary> | undefined;

function loadLibrary() {
  const mode = corpusMode();
  const { data, books, articles } = readCorpus(mode);
  const { manifest, analyze } = analyzerFor(data, articles.size);
  const { articleIds, terms } = readIndex(mode, manifest, articles);
  const rankedArticles = [...articles.values()];
  const byId = new Map(articleIds.map((id, position) => [id.toLowerCase(), rankedArticles[position]]));
  const articleNumbers = new Map<string, Article[]>();
  const articlePages = new Map<string, number>();

  for (const { entries } of books.values()) {
    for (let i = 0; i < entries.length; i += 1) {
      articlePages.set(entries[i].id, Math.floor(i / articlesPerPage) + 1);
    }
  }

  for (const article of rankedArticles) {
    const number = foldDigits(String(article.number).trim().toLowerCase());
    if (!number) continue;
    const matches = articleNumbers.get(number);
    if (matches) matches.push(article);
    else articleNumbers.set(number, [article]);
  }
  return { mode, books, articles, byId, articleNumbers, articlePages, analyze, rank: createRanker(rankedArticles, terms, analyze) };
}

function getLibrary() {
  return library ??= loadLibrary();
}

export function librarySummary() {
  const { books, articles } = getLibrary();
  return { bookCount: books.size, articleCount: articles.size };
}

export function listBooks(query = "") {
  const needle = query.normalize("NFC").toLowerCase();
  return [...getLibrary().books.values()]
    .filter(({ book }) => !needle || [book.title, book.subtitle, book.id].join(" ").normalize("NFC").toLowerCase().includes(needle))
    .map(({ book, entries }) => ({
      id: book.id,
      title: book.title,
      subtitle: book.subtitle,
      category: book.category,
      scope: book.scope,
      sourceUrl: book.sourceUrl,
      pdfUrl: book.pdfUrl,
      publicationDate: book.publicationDate,
      articleCount: entries.length,
    }));
}

export function listArticleSitemapEntries() {
  const { books } = getLibrary();
  const entries: { id: string; publicationDate: string }[] = [];
  for (const { book, entries: articles } of books.values()) {
    for (const article of articles) {
      entries.push({ id: article.id, publicationDate: book.publicationDate });
    }
  }
  return entries;
}

export function getBook(id: string) {
  const entry = getLibrary().books.get(id);
  if (!entry) return null;
  return entry;
}

export function getArticle(id: string) {
  const { articles, books } = getLibrary();
  const article = articles.get(id);
  if (!article) return null;
  const parent = books.get(article.bookId);
  if (!parent) return null;
  const { book, entries } = parent;
  const index = entries.indexOf(article);
  return { article, book, previous: entries[index - 1]?.id, next: entries[index + 1]?.id };
}

export function summarizeArticle({ id, title, number, chapter, section, text, bookId }: Article) {
  const { books, articlePages } = getLibrary();
  return { id, title, number, chapter, section, text, book: books.get(bookId)?.book, bookPage: articlePages.get(id) ?? 1 };
}

export function searchArticles(query: string, rerankLimit = 50) {
  const { byId, articleNumbers, rank, analyze } = getLibrary();
  const exact = byId.get(query.toLowerCase());
  if (exact) return [exact];

  const number = foldDigits(query.toLowerCase()).replace(/^(?:article|មាត្រា)\s*/u, "");
  return articleNumbers.get(number) ?? rank(analyze(query), rerankLimit);
}
