import { Suspense } from "react";
import Link from "next/link";
import GlobalSearch from "./global-search";
import type { Book } from "@/server/corpus";
import type { listBooks, summarizeArticle } from "@/server/library";

export type SearchParams = Promise<Record<string, string | string[] | undefined>>;
type PageNumber = { current: number; totalPages: number };

export const bookPageSize = 12;
export const maxBookPageSize = 120;
export const articlePageSize = 3;
const digits = "០១២៣៤៥៦៧៨៩";

export function khmerNumber(value: number) {
  const formatted = Math.trunc(value).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return khmerDigits(formatted);
}

export function khmerDigits(value: string) {
  return value.replace(/[0-9]/g, (digit) => digits[Number(digit)]);
}

export function readParam(value: unknown, maxLength = 120) {
  return typeof value === "string" ? value.trim().slice(0, maxLength) : "";
}

export function pageOf<T>(items: T[], requestedPage: unknown, pageSize = bookPageSize) {
  const totalPages = Math.max(1, Math.ceil(items.length / pageSize));
  const parsed = Number(readParam(requestedPage, 12));
  const current = Number.isSafeInteger(parsed) ? Math.min(totalPages, Math.max(1, parsed)) : 1;
  const start = (current - 1) * pageSize;
  return { items: items.slice(start, start + pageSize), current, totalPages };
}

export function Pagination({ pathname, filters = {}, current, totalPages, labeled = false }: PageNumber & {
  pathname: string;
  filters?: Record<string, string>;
  labeled?: boolean;
}) {
  if (totalPages === 1) return null;
  const href = (page: number) => `${pathname}?${new URLSearchParams({ ...filters, page: String(page) })}`;
  const start = Math.max(1, Math.min(current - 1, totalPages - 2));
  const pages = [...new Set([1, start, start + 1, Math.min(start + 2, totalPages), totalPages])];

  return (
    <nav className="pagination" aria-label="ការរុករកតាមទំព័រ">
      {current > 1 && <Link className="button secondary pagination-direction" href={href(current - 1)} aria-label="ទំព័រមុន">
        <span aria-hidden="true">←</span>{labeled && <span className="pagination-label">ទំព័រមុន</span>}
      </Link>}
      {pages.map((page, index) => (
        <span className="pagination-item" key={page}>
          {index > 0 && page - pages[index - 1] > 1 && <span aria-hidden="true">…</span>}
          <Link className={page === current ? "button primary" : "button secondary"} href={href(page)}
            aria-current={page === current ? "page" : undefined} aria-label={`ទំព័រ ${khmerNumber(page)}`}>
            {khmerNumber(page)}
          </Link>
        </span>
      ))}
      {current < totalPages && <Link className="button secondary pagination-direction" href={href(current + 1)} aria-label="ទំព័របន្ទាប់">
        {labeled && <span className="pagination-label">ទំព័របន្ទាប់</span>}<span aria-hidden="true">→</span>
      </Link>}
    </nav>
  );
}

export function EmptyState({ title, message }: { title: string; message: string }) {
  return <div className="empty"><strong>{title}</strong><p>{message}</p></div>;
}

export function LibrarySearch({ hero = false }: { hero?: boolean }) {
  return (
    <Suspense fallback={<div className={hero ? "hero-search-placeholder" : "global-search search-placeholder"} aria-hidden="true" />}>
      <GlobalSearch hero={hero} />
    </Suspense>
  );
}

type SourceMetadata = Pick<Book, "publicationDate" | "sourceUrl" | "pdfUrl">;

function publicationLabel(publicationDate: string, compact: boolean) {
  if (!publicationDate) return "";
  const date = compact ? /^\d{4}/u.exec(publicationDate)?.[0] ?? publicationDate : publicationDate;
  return `${compact || date.length === 4 ? "ឆ្នាំ" : "កាលបរិច្ឆេទ"} ${khmerDigits(date)}`;
}

export function BookMetadata({ book, compact = false }: { book: SourceMetadata; compact?: boolean }) {
  const { publicationDate, sourceUrl, pdfUrl } = book;
  const date = publicationLabel(publicationDate, compact);
  if (!date && !sourceUrl && !pdfUrl) return null;

  return (
    <div className="book-metadata">
      {date && <span>{date}</span>}
      {sourceUrl && <a href={sourceUrl} className="text-link">ប្រភពដើម ↗</a>}
      {pdfUrl && pdfUrl !== sourceUrl && <a href={pdfUrl} className="text-link">ឯកសារដើម ↗</a>}
    </div>
  );
}

export type ArticleListItem = {
  id: string;
  title: string;
  number: string;
  chapter: string;
  section?: string;
  snippet?: string;
  text?: string;
  book?: Book;
  bookPage?: number;
  referenceFrom?: string;
  referenceRelation?: "cited_by_main" | "cites_main";
};

export function ArticleList({
  articles,
  showBook = false,
  fullText = false,
}: {
  articles: ArticleListItem[];
  showBook?: boolean;
  fullText?: boolean;
}) {
  return (
    <ul className="article-list">
      {articles.map(({ id, title, number, chapter, section, snippet, text, book, bookPage, referenceFrom, referenceRelation }) => {
        const bookHref = book ? `/books/${encodeURIComponent(book.id)}` : "";
        const articleInBookHref = book
          ? `${bookHref}${bookPage && bookPage > 1 ? `?page=${bookPage}` : ""}#article-${encodeURIComponent(id)}`
          : "";
        return (
          <li
            id={`article-${encodeURIComponent(id)}`}
            className={fullText ? "article-card full-article" : "article-card"}
            key={id}
          >
            <div className="article-card-heading">
              <div>
                {showBook && (
                  <p className="article-book" lang="km">
                    {bookHref ? <a href={bookHref}>{title}</a> : title}
                  </p>
                )}
                <h2><a href={`/articles/${encodeURIComponent(id)}`}>មាត្រា {khmerDigits(number)}</a></h2>
              </div>
              {(chapter || referenceFrom) && (
                <span className="badge" lang="km">
                  {referenceFrom
                    ? referenceRelation === "cites_main"
                      ? `យោងមាត្រា ${khmerDigits(referenceFrom)}`
                      : `យោងពីមាត្រា ${khmerDigits(referenceFrom)}`
                    : `${chapter}${fullText && section ? ` · ${section}` : ""}`}
                </span>
              )}
            </div>
            {fullText ? (
              <div className="legal-text article-body" lang="km" dir="auto">{text ?? snippet}</div>
            ) : (
              <p className="excerpt" lang="km" dir="auto">{snippet}</p>
            )}
            {showBook && book && (
              <div className="article-card-footer">
                <BookMetadata book={book} compact />
                <a className="button secondary article-read-book" href={articleInBookHref} lang="km" title={`អាន ${title}`}>
                  <span>អាន {title}</span>
                </a>
              </div>
            )}
          </li>
        );
      })}
    </ul>
  );
}

export const featuredCategories = [
  "ច្បាប់ដឹកជញ្ជូន និងហេដ្ឋារចនាសម្ព័ន្ធ",
  "ច្បាប់ពាណិជ្ជកម្ម និងធុរកិច្ច",
  "ច្បាប់ហិរញ្ញវត្ថុ និងពន្ធដារ",
  "ច្បាប់រដ្ឋធម្មនុញ្ញ និងរដ្ឋបាល",
];

export function BookList({ books, catalog = false }: { books: ReturnType<typeof listBooks>; catalog?: boolean }) {
  if (catalog) {
    return (
      <ul className="books-grid">
        {books.map((book) => {
          const date = publicationLabel(book.publicationDate, true);
          const bookHref = `/books/${encodeURIComponent(book.id)}`;
          const documentHref = book.pdfUrl || book.sourceUrl;
          const titleLength = [...new Intl.Segmenter("km", { granularity: "grapheme" }).segment(book.title)].length;
          const titleSize = titleLength > 110 ? 11 : titleLength > 80 ? 12 : titleLength > 55 ? 14 : 17;
          return (
            <li key={book.id} className="book-card catalog-book">
              <a className="book-cover" href={bookHref} lang="km" aria-label={`អាន ${book.title}`}>
                <span className="book-cover-spine" aria-hidden="true" />
                {book.category && <span className="book-cover-category">{book.category}</span>}
                <h2 className="book-cover-title" style={{ fontSize: `${titleSize}px` }}>{book.title}</h2>
                <span className="book-cover-meta">{khmerNumber(book.articleCount)} មាត្រា{date && ` · ${date}`}</span>
              </a>
              <h2 className="catalog-book-title" lang="km">
                <a href={bookHref}>{book.title}</a>
              </h2>
              <div className="book-actions">
                <a className="button primary" href={bookHref}>អានច្បាប់</a>
                {documentHref && <a className="button secondary" href={documentHref}>
                  {book.pdfUrl ? "ឯកសារដើម" : "ប្រភពដើម"} <span aria-hidden="true">↗</span>
                </a>}
              </div>
            </li>
          );
        })}
      </ul>
    );
  }

  return (
    <ul className="books-grid">
      {books.map((book) => (
        <li key={book.id} className="book-card">
          {book.category && <span className="category">{book.category}</span>}
          <h2 className="book-title" lang="km">
            <a href={`/books/${encodeURIComponent(book.id)}`}>{book.title}</a>
          </h2>
          <div className="book-footer">
            <span>{khmerNumber(book.articleCount)} មាត្រា</span>
            <BookMetadata book={book} compact />
          </div>
        </li>
      ))}
    </ul>
  );
}
