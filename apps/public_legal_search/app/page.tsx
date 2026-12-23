import { BookList, EmptyState, LibrarySearch, Pagination, bookPageSize, featuredCategories, khmerNumber, maxBookPageSize, pageOf, readParam, type SearchParams } from "@/components/library";
import { BookCatalogResults } from "@/components/book-catalog-results";
import { CatalogFilters } from "@/components/catalog-filters";
import { listBooks } from "@/server/library";

const titleOrder = new Intl.Collator("km");

export default async function Home({ searchParams }: { searchParams: SearchParams }) {
  const params = await searchParams;
  const query = readParam(params.q);
  const scope = readParam(params.scope);
  const category = readParam(params.category);
  const sort = params.sort === "oldest" || params.sort === "title" ? params.sort : "newest";
  const books = listBooks();
  const categories = new Set(books.map((book) => book.category).filter(Boolean));
  const categoryChips = [...new Set([...featuredCategories.filter((name) => categories.has(name)), ...[...categories].sort(titleOrder.compare)])];
  const scopes = [...new Set(books.map((book) => book.scope))];
  const visible = (query ? listBooks(query) : books).filter((book) =>
    (!scope || book.scope === scope) && (!category || category === book.category));
  visible.sort((first, second) => {
    if (sort === "title") return titleOrder.compare(first.title, second.title);
    if (!first.publicationDate || !second.publicationDate) {
      return Number(Boolean(second.publicationDate)) - Number(Boolean(first.publicationDate));
    }
    const byDate = first.publicationDate.localeCompare(second.publicationDate);
    return sort === "oldest" ? byDate : -byDate;
  });
  const requestedSize = Number(readParam(params.size, 12));
  const pageSize = Number.isInteger(requestedSize) && requestedSize > 0
    ? Math.min(requestedSize, maxBookPageSize) : bookPageSize;
  const page = pageOf(visible, params.page, pageSize);
  const filters = { q: query, scope, sort, size: String(pageSize) };
  const categoryHref = (name: string) => `/?${new URLSearchParams({ ...filters, category: name })}`;

  return (
    <section className="catalog-screen book-catalog">
      <div className="catalog-hero">
        <h1>តើអ្នកកំពុងស្វែងរកច្បាប់អ្វី?</h1>
        <LibrarySearch hero />
      </div>
      <div className="catalog-content">
        <nav className="category-chips" aria-label="ប្រភេទច្បាប់">
          {["", ...categoryChips].map((name) => (
            <a key={name} href={categoryHref(name)} aria-current={category === name ? "true" : undefined}>
              {name || "ទាំងអស់"}
            </a>
          ))}
        </nav>
        <div className="catalog-toolbar">
          <p className="results-count">{khmerNumber(visible.length)} សៀវភៅ</p>
          <CatalogFilters query={query} category={category} scope={scope} scopes={scopes} sort={sort} pageSize={pageSize} />
        </div>
        <BookCatalogResults key={JSON.stringify([query, scope, category, sort])}
          count={visible.length} current={page.current} pageSize={pageSize} maxPageSize={maxBookPageSize}
          pagination={<Pagination pathname="/" filters={{ ...filters, category }} labeled {...page} />}>
          {visible.length ? <BookList books={page.items} catalog />
            : <EmptyState title="រកមិនឃើញសៀវភៅ" message="សាកល្បងជម្រើសច្រោះផ្សេងទៀត។" />}
        </BookCatalogResults>
      </div>
    </section>
  );
}
