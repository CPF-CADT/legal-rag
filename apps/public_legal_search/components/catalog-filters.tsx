"use client";

export function CatalogFilters({ query, category, scope, scopes, sort, pageSize }: {
  query: string;
  category: string;
  scope: string;
  scopes: string[];
  sort: string;
  pageSize: number;
}) {
  return (
    <form className="catalog-filters" action="/" aria-label="ច្រោះសៀវភៅ"
      onChange={(event) => event.currentTarget.requestSubmit()}>
      {query && <input type="hidden" name="q" value={query} />}
      {category && <input type="hidden" name="category" value={category} />}
      <input type="hidden" name="size" value={pageSize} />
      <label>
        បណ្ដុំសៀវភៅ
        <select name="scope" defaultValue={scope}>
          <option value="">បណ្ដុំទាំងអស់</option>
          {scopes.includes("core") && <option value="core">ក្រមច្បាប់</option>}
          {scopes.includes("other") && <option value="other">ច្បាប់ផ្សេងៗ</option>}
        </select>
      </label>
      <label>
        តម្រៀប
        <select name="sort" defaultValue={sort}>
          <option value="newest">ថ្មីបំផុត</option>
          <option value="oldest">ចាស់បំផុត</option>
          <option value="title">តាមចំណងជើង</option>
        </select>
      </label>
      <noscript><button className="button secondary" type="submit">ច្រោះបញ្ជី</button></noscript>
    </form>
  );
}
