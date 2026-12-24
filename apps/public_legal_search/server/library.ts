import "server-only";

import { createRanker, foldDigits } from "./bm25.ts";
import { corpusMode, readCorpus, type Article } from "./corpus.ts";
import { analyzerFor, readIndex, readReferenceIndex } from "./index-store.ts";

const articlesPerPage = 20;
const maxSearchResults = 100;
let library: ReturnType<typeof loadLibrary> | undefined;

const legalSearchKeywords: { terms: string[]; categories?: string[]; allBooks?: boolean }[] = [
  { terms: ["ច្បាប់ និងលិខិតបទដ្ឋានគតិយុត្ត", "Cambodian laws and legal regulations"], allBooks: true },
  { terms: ["ក្រមរដ្ឋប្បវេណីកម្ពុជា", "Cambodian Civil Code"], categories: ["Civil and Family Law"] },
  { terms: ["ក្រមព្រហ្មទណ្ឌកម្ពុជា", "Cambodian Criminal Code"], categories: ["Criminal Law"] },
  { terms: ["ក្រមនីតិវិធីរដ្ឋប្បវេណី", "Cambodian Code of Civil Procedure"], categories: ["Civil and Family Law"] },
  { terms: ["ក្រមនីតិវិធីព្រហ្មទណ្ឌ", "Cambodian Code of Criminal Procedure"], categories: ["Criminal Law"] },
  { terms: ["ច្បាប់រដ្ឋធម្មនុញ្ញកម្ពុជា", "Cambodian Constitutional Law"], categories: ["Constitutional and Administrative Law"] },
  { terms: ["ច្បាប់ពាណិជ្ជកម្មកម្ពុជា", "Cambodian Commercial Law"], categories: ["Commercial and Business Law"] },
  { terms: ["ច្បាប់ការងារកម្ពុជា", "Cambodian Labor Law"], categories: ["Labor and Social Protection Law"] },
  { terms: ["ច្បាប់ដីធ្លីកម្ពុជា", "Cambodian Land Law"], categories: ["Land and Environmental Law"] },
  { terms: ["សាលក្រមតុលាការកម្ពុជា", "សេចក្តីសម្រេចតុលាការកម្ពុជា", "Cambodian court judgments", "Cambodian court decisions"] },
  { terms: ["ឯកសារស្រាវជ្រាវផ្នែកច្បាប់", "Cambodian legal research papers"] },
  { terms: ["បណ្ណាល័យសម្រាប់និស្សិតច្បាប់", "បណ្ណាល័យនិស្សិតច្បាប់", "សៀវភៅនិស្សិតច្បាប់", "ឯកសារនិស្សិតច្បាប់"] },
];

function keywordMatch(query: string) {
  const needle = query.normalize("NFC").trim().toLowerCase();
  return legalSearchKeywords.find(({ terms }) => terms.some((term) => term.normalize("NFC").toLowerCase() === needle));
}

function loadLibrary() {
  const mode = corpusMode();
  const { data, books, articles } = readCorpus(mode);
  const { manifest, analyze } = analyzerFor(data, articles.size);
  const { articleIds, terms } = readIndex(mode, manifest, articles);
  const rankedArticles = [...articles.values()];
  const byId = new Map(articleIds.map((id, position) => [id.toLowerCase(), rankedArticles[position]]));
  const articleNumbers = new Map<string, Article[]>();
  const articlesByBookNumber = new Map<string, Article>();
  const articlePages = new Map<string, number>();

  for (const { entries } of books.values()) {
    for (let i = 0; i < entries.length; i += 1) {
      articlePages.set(entries[i].id, Math.floor(i / articlesPerPage) + 1);
    }
  }

  for (const article of rankedArticles) {
    const number = foldDigits(String(article.number).trim().toLowerCase());
    if (!number) continue;
    articlesByBookNumber.set(`${article.bookId}\0${articleNumberKey(article.number)}`, article);
    const matches = articleNumbers.get(number);
    if (matches) matches.push(article);
    else articleNumbers.set(number, [article]);
  }
  const articlesCitingBookNumber = readReferenceIndex(mode, manifest.corpusSha256, articles);
  return { mode, books, articles, byId, articleNumbers, articlesByBookNumber, articlesCitingBookNumber, articlePages, analyze, rank: createRanker(rankedArticles, terms, analyze) };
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
  const keyword = keywordMatch(query);
  return [...getLibrary().books.values()]
    .filter(({ book }) => !needle || (keyword
      ? keyword.allBooks || keyword.categories?.includes(book.category)
      : [book.title, book.subtitle, book.id, book.category].join(" ").normalize("NFC").toLowerCase().includes(needle)))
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
  const entry = getLibrary().books.get(decodeRouteId(id));
  if (!entry) return null;
  return entry;
}

export function getArticle(id: string) {
  const { articles, books } = getLibrary();
  const article = articles.get(decodeRouteId(id));
  if (!article) return null;
  const parent = books.get(article.bookId);
  if (!parent) return null;
  const { book, entries } = parent;
  const index = entries.indexOf(article);
  return { article, book, previous: entries[index - 1]?.id, next: entries[index + 1]?.id };
}

function decodeRouteId(id: string) {
  try {
    return decodeURIComponent(id);
  } catch {
    return id;
  }
}

export function summarizeArticle({ id, title, number, chapter, section, text, bookId, referenceFrom, referenceRelation }: Article) {
  const { books, articlePages } = getLibrary();
  return { id, title, number, chapter, section, text, referenceFrom, referenceRelation, book: books.get(bookId)?.book, bookPage: articlePages.get(id) ?? 1 };
}

export function searchArticles(query: string, rerankLimit = 50) {
  const { byId, articleNumbers, articlesByBookNumber, articlesCitingBookNumber, rank, analyze, books } = getLibrary();
  const keyword = keywordMatch(query);
  if (keyword?.allBooks || keyword?.categories?.length) {
    const matchingBookIds = new Set([...books.values()]
      .filter(({ book }) => keyword.allBooks || keyword.categories?.includes(book.category))
      .map(({ book }) => book.id));
    return [...getLibrary().articles.values()].filter((article) => matchingBookIds.has(article.bookId)).slice(0, maxSearchResults);
  }
  const exact = byId.get(query.toLowerCase());
  let mains: Article[];
  if (exact) {
    mains = [exact];
  } else {
    const number = foldDigits(query.toLowerCase()).replace(/^(?:article|មាត្រា)\s*/u, "");
    mains = articleNumbers.get(number) ?? rank(analyze(query), rerankLimit);
  }

  const expanded: Article[] = [];
  const mainsById = new Map(mains.map((article) => [article.id.toLowerCase(), article]));
  const seen = new Set<string>();
  for (const main of mains) {
    if (seen.has(main.id.toLowerCase())) continue;
    expanded.push(main);
    seen.add(main.id.toLowerCase());
    const related: { target: Article; relation: "cited_by_main" | "cites_main" }[] = [];
    for (const reference of main.references) {
      const target = articlesByBookNumber.get(`${main.bookId}\0${articleNumberKey(reference)}`);
      if (target) related.push({ target, relation: "cited_by_main" });
    }
    related.push(...(articlesCitingBookNumber.get(`${main.bookId}\0${articleNumberKey(main.number)}`) ?? [])
      .map((target) => ({ target, relation: "cites_main" as const })));
    for (const { target, relation } of related) {
      if (seen.has(target.id.toLowerCase())) continue;
      seen.add(target.id.toLowerCase());
      expanded.push({
        ...(mainsById.get(target.id.toLowerCase()) ?? target),
        referenceFrom: main.number,
        referenceRelation: relation,
      });
    }
  }
  return expanded.slice(0, maxSearchResults);
}

function articleNumberKey(value: string) {
  const number = foldDigits(value.trim());
  return /^\d+$/u.test(number) ? String(Number(number)) : number;
}
