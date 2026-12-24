import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { ArticleList, BookMetadata, EmptyState, LibrarySearch, Pagination, khmerNumber, pageOf, readParam, type SearchParams } from "@/components/library";
import { PageSizeSelect } from "@/components/page-size-select";
import { getBook } from "@/server/library";

const defaultArticlesPerPage = 20;
const articleSizeOptions = [20, 50, 100];

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const { id } = await params;
  const entry = getBook(id);
  if (!entry) return {};
  const { book, entries } = entry;
  const description = `${book.title}${book.category ? ` · ${book.category}` : ""} · ${khmerNumber(entries.length)} មាត្រា`;
  return {
    title: book.title,
    description,
    alternates: { canonical: `/books/${encodeURIComponent(id)}` },
    openGraph: { title: book.title, description },
  };
}

export default async function Book({ params, searchParams }: { params: Promise<{ id: string }>; searchParams: SearchParams }) {
  const { id } = await params;
  const entry = getBook(id);
  if (!entry) notFound();

  const { book, entries } = entry;
  const filters = await searchParams;
  const chapter = readParam(filters.chapter);
  const rawSize = readParam(filters.size, 12);
  const showAll = rawSize === "all";
  const parsedSize = Number(rawSize);
  const pageSize = showAll
    ? Math.max(1, entries.length)
    : articleSizeOptions.includes(parsedSize)
      ? parsedSize
      : defaultArticlesPerPage;
  const sizeValue = showAll ? "all" : String(pageSize);

  const chapters = [...new Set(entries.map((article) => article.chapter).filter(Boolean))];
  const visible = chapter ? entries.filter((article) => article.chapter === chapter) : entries;
  const page = pageOf(visible, filters.page, showAll ? Math.max(1, visible.length) : pageSize);
  const first = (page.current - 1) * pageSize + 1;
  const paginationFilters: Record<string, string> = {};
  if (chapter) paginationFilters.chapter = chapter;
  if (sizeValue !== String(defaultArticlesPerPage)) paginationFilters.size = sizeValue;
  const bookPathname = `/books/${encodeURIComponent(id)}`;

  return (
    <section className="catalog-screen">
      <a className="back" href="/">← សៀវភៅទាំងអស់</a>
      <div className="book-banner">
        {book.category && <span className="badge blue">{book.category}</span>}
        <h1 lang="km">{book.title}</h1>
        <BookMetadata book={book} />
      </div>
      <div className="catalog-tools">
        <LibrarySearch />
        {chapters.length > 0 && (
          <form className="filters" aria-label="ច្រោះមាត្រា">
            {sizeValue !== String(defaultArticlesPerPage) && <input type="hidden" name="size" value={sizeValue} />}
            <div>
              <label htmlFor="chapter">ជំពូក</label>
              <select id="chapter" name="chapter" defaultValue={chapter}>
                <option value="">ជំពូកទាំងអស់</option>
                {chapters.map((name) => <option lang="km" key={name}>{name}</option>)}
              </select>
            </div>
            <button className="button secondary">ច្រោះបញ្ជី</button>
          </form>
        )}
      </div>
      <div className="list-toolbar">
        <p className="results-count">
          {page.totalPages > 1 && `${khmerNumber(first)}–${khmerNumber(first + page.items.length - 1)} / `}
          {khmerNumber(visible.length)} មាត្រា
        </p>
        <PageSizeSelect
          pathname={bookPathname}
          filters={chapter ? { chapter } : {}}
          value={sizeValue}
          options={articleSizeOptions}
          includeAll
        />
      </div>
      <div className="catalog-results">
        {visible.length ? <ArticleList articles={page.items} fullText />
          : <EmptyState title="រកមិនឃើញមាត្រា" message="សូមជ្រើសរើសជំពូកផ្សេងទៀត។" />}
      </div>
      <Pagination pathname={bookPathname} filters={paginationFilters} labeled {...page} />
    </section>
  );
}
