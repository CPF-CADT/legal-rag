import { ArticleSearchResults } from "@/components/article-search-results";
import { BookList, EmptyState, LibrarySearch, Pagination, khmerNumber, pageOf, readParam, type SearchParams } from "@/components/library";
import { listBooks, searchArticles, summarizeArticle } from "@/server/library";

export const metadata = {
  title: "ស្វែងរកក្នុងបណ្ណាល័យ",
  robots: { index: false, follow: true },
};

export default async function Search({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  const query = readParam(params.q, 180);
  const byBook = params.type === "book";
  const type = byBook ? "book" : "article";
  const books = query && byBook ? listBooks(query) : [];
  const articles = query && !byBook ? searchArticles(query, 50) : [];
  const count = byBook ? books.length : articles.length;
  const bookPage = pageOf(books, params.page);

  return (
    <section className="catalog-screen">
      <a href="/" className="back">← សៀវភៅទាំងអស់</a>
      <div className="book-banner">
        <h1>{byBook ? "ស្វែងរកសៀវភៅ" : "ស្វែងរកមាត្រា"}</h1>
      </div>
      <LibrarySearch />
      {query && <p className="results-count">{khmerNumber(count)} លទ្ធផល</p>}
      <div className="catalog-results">
        {byBook ? (
          count > 0 ? <BookList books={bookPage.items} /> : (
            <EmptyState title={query ? "រកមិនឃើញសៀវភៅដែលត្រូវគ្នា" : "ស្វែងរកសៀវភៅ"}
              message={query ? "សាកល្បងចំណងជើង ឬលេខសម្គាល់សៀវភៅផ្សេងទៀត។" : "បញ្ចូលចំណងជើង ឬលេខសម្គាល់សៀវភៅក្នុងប្រអប់ស្វែងរក។"} />
          )
        ) : (
          count > 0 ? (
            <ArticleSearchResults
              query={query}
              initialItems={articles.slice(0, 20).map(summarizeArticle)}
              totalCount={count}
            />
          ) : (
            <EmptyState title={query ? "រកមិនឃើញមាត្រាដែលត្រូវគ្នា" : "ស្វែងរកក្នុងបណ្ណាល័យ"}
              message={query ? "សាកល្បងពាក្យគន្លឹះ លេខមាត្រា ឬលេខសម្គាល់ផ្សេងទៀត។" : "បញ្ចូលពាក្យគន្លឹះ លេខមាត្រា ឬលេខសម្គាល់មាត្រាក្នុងប្រអប់ស្វែងរក។"} />
          )
        )}
      </div>
      {byBook && <Pagination pathname="/search" filters={{ type, q: query }} {...bookPage} />}
    </section>
  );
}
