import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { ArticleList, BookMetadata, EmptyState, LibrarySearch, Pagination, khmerNumber, pageOf, readParam, type SearchParams } from "@/components/library";
import { getBook } from "@/server/library";

const articlesPerPage = 20;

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
  const chapters = [...new Set(entries.map((article) => article.chapter).filter(Boolean))];
  const visible = chapter ? entries.filter((article) => article.chapter === chapter) : entries;
  const page = pageOf(visible, filters.page, articlesPerPage);
  const first = (page.current - 1) * articlesPerPage + 1;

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
      <p className="results-count">
        {page.totalPages > 1 && `${khmerNumber(first)}–${khmerNumber(first + page.items.length - 1)} / `}
        {khmerNumber(visible.length)} មាត្រា
      </p>
      <div className="catalog-results">
        {visible.length ? <ArticleList articles={page.items} fullText />
          : <EmptyState title="រកមិនឃើញមាត្រា" message="សូមជ្រើសរើសជំពូកផ្សេងទៀត។" />}
      </div>
      <Pagination pathname={`/books/${encodeURIComponent(id)}`} filters={chapter ? { chapter } : {}} labeled {...page} />
    </section>
  );
}
