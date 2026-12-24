import { ArticleList, BookList, EmptyState, LibrarySearch, Pagination, bookPageSize, khmerNumber, pageOf, readParam, type SearchParams } from "@/components/library";
import { PageSizeSelect } from "@/components/page-size-select";
import { listBooks, searchArticles, summarizeArticle } from "@/server/library";

const articleSizeOptions = [20, 50, 100];
const bookSizeOptions = [12, 24, 48, 96];
const MAX_RERANK_LIMIT = 550;

export const metadata = {
  title: "ស្វែងរកក្នុងបណ្ណាល័យ",
  robots: { index: false, follow: true },
};

export default async function Search({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  const query = readParam(params.q, 180);
  const byBook = params.type === "book";
  const type = byBook ? "book" : "article";

  const sizeOptions = byBook ? bookSizeOptions : articleSizeOptions;
  const defaultSize = byBook ? bookPageSize : 20;
  const parsedSize = Number(readParam(params.size, 12));
  const pageSize = sizeOptions.includes(parsedSize) ? parsedSize : defaultSize;
  const requestedPage = Number(readParam(params.page, 12));
  const safePage = Number.isSafeInteger(requestedPage) && requestedPage > 0 ? requestedPage : 1;

  const books = query && byBook ? listBooks(query) : [];
  const rerankLimit = Math.min(MAX_RERANK_LIMIT, Math.max(50, safePage * pageSize));
  const articles = query && !byBook ? searchArticles(query, rerankLimit) : [];
  const count = byBook ? books.length : articles.length;
  const pagination = byBook ? pageOf(books, params.page, pageSize) : pageOf(articles, params.page, pageSize);
  const first = (pagination.current - 1) * pageSize + 1;

  const paginationFilters: Record<string, string> = { type, q: query };
  if (pageSize !== defaultSize) paginationFilters.size = String(pageSize);

  return (
    <section className="catalog-screen">
      <a href="/" className="back">← សៀវភៅទាំងអស់</a>
      <div className="book-banner">
        <h1>{byBook ? "ស្វែងរកសៀវភៅ" : "ស្វែងរកមាត្រា"}</h1>
      </div>
      <LibrarySearch />
      {query && (
        <div className="list-toolbar">
          <p className="results-count">
            {count > 0 && pagination.totalPages > 1 && `${khmerNumber(first)}–${khmerNumber(first + pagination.items.length - 1)} / `}
            {khmerNumber(count)} លទ្ធផល
          </p>
          <PageSizeSelect
            pathname="/search"
            filters={{ type, q: query }}
            value={String(pageSize)}
            options={sizeOptions}
          />
        </div>
      )}
      <div className={`catalog-results${byBook ? " book-catalog" : ""}`}>
        {byBook ? (
          count > 0 ? <BookList books={books.slice((pagination.current - 1) * pageSize, pagination.current * pageSize)} catalog /> : (
            <EmptyState title={query ? "រកមិនឃើញសៀវភៅដែលត្រូវគ្នា" : "ស្វែងរកសៀវភៅ"}
              message={query ? "សាកល្បងចំណងជើង ឬលេខសម្គាល់សៀវភៅផ្សេងទៀត។" : "បញ្ចូលចំណងជើង ឬលេខសម្គាល់សៀវភៅក្នុងប្រអប់ស្វែងរក។"} />
          )
        ) : (
          count > 0 ? (
            <ArticleList
              articles={articles.slice((pagination.current - 1) * pageSize, pagination.current * pageSize).map(summarizeArticle)}
              showBook
              fullText
            />
          ) : (
            <EmptyState title={query ? "រកមិនឃើញមាត្រាដែលត្រូវគ្នា" : "ស្វែងរកក្នុងបណ្ណាល័យ"}
              message={query ? "សាកល្បងពាក្យគន្លឹះ លេខមាត្រា ឬលេខសម្គាល់ផ្សេងទៀត។" : "បញ្ចូលពាក្យគន្លឹះ លេខមាត្រា ឬលេខសម្គាល់មាត្រាក្នុងប្រអប់ស្វែងរក។"} />
          )
        )}
      </div>
      {query && count > 0 && (
        <Pagination pathname="/search" filters={paginationFilters} labeled {...pagination} />
      )}
    </section>
  );
}
