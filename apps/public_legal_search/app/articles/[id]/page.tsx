import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { BookMetadata, LibrarySearch, khmerDigits } from "@/components/library";
import { getArticle } from "@/server/library";

export async function generateMetadata({ params }: { params: Promise<{ id: string }> }): Promise<Metadata> {
  const { id } = await params;
  const result = getArticle(id);
  if (!result) return {};
  const { article, book } = result;
  const title = `មាត្រា ${khmerDigits(article.number)} · ${book.title}`;
  const description = article.text.replace(/\s+/gu, " ").trim().slice(0, 160);
  return {
    title,
    description,
    alternates: { canonical: `/articles/${encodeURIComponent(id)}` },
    openGraph: { title, description },
  };
}

export default async function Article({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const result = getArticle(id);
  if (!result) notFound();
  const { article, book, next, previous } = result;

  return (
    <>
      <a className="back" href={`/books/${encodeURIComponent(book.id)}`}>← ត្រឡប់ទៅសៀវភៅ</a>
      <div className="reader-search"><LibrarySearch /></div>
      <article className="reader">
        <header>
          <p className="article-book" lang="km">{book.title}</p>
          <h1>មាត្រា {khmerDigits(article.number)}</h1>
          {article.chapter && <p lang="km">{article.chapter}{article.section && ` · ${article.section}`}</p>}
          <BookMetadata book={book} />
        </header>
        <div className="legal-text" lang="km" dir="auto">{article.text}</div>
      </article>
      {(previous || next) && (
        <nav className="pagination" aria-label="មាត្រាមុន និងមាត្រាបន្ទាប់">
          {previous && <a className="button secondary" href={`/articles/${encodeURIComponent(previous)}`}>← មាត្រាមុន</a>}
          {next && <a className="button secondary" href={`/articles/${encodeURIComponent(next)}`}>មាត្រាបន្ទាប់ →</a>}
        </nav>
      )}
    </>
  );
}
