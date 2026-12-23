"use client";

import { useState } from "react";
import { ArticleList, khmerNumber, type ArticleListItem } from "./library";

const LOAD_STEP = 20;

export function ArticleSearchResults({
  query,
  initialItems,
  totalCount,
}: {
  query: string;
  initialItems: ArticleListItem[];
  totalCount: number;
}) {
  const [items, setItems] = useState(initialItems);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const remaining = Math.max(0, totalCount - items.length);

  const loadMore = async () => {
    if (loading || remaining <= 0) return;
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams({
        q: query,
        offset: String(items.length),
        limit: String(LOAD_STEP),
      });
      const response = await fetch(`/api/search?${params}`);
      if (!response.ok) throw new Error("Request failed");
      const data = (await response.json()) as { items: ArticleListItem[] };
      setItems((prev) => [...prev, ...data.items]);
    } catch {
      setError("មិនអាចទាញយកលទ្ធផលបន្ថែមបានទេ។ សូមព្យាយាមម្តងទៀត។");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="article-search-results">
      <ArticleList articles={items} showBook fullText />
      {error && <p className="results-count" role="alert">{error}</p>}
      {remaining > 0 && (
        <div className="load-more-wrap">
          <button
            type="button"
            className="button secondary load-more-button"
            onClick={() => void loadMore()}
            disabled={loading}
          >
            {loading
              ? "កំពុងទាញយក…"
              : `បង្ហាញបន្ថែម (${khmerNumber(Math.min(LOAD_STEP, remaining))} ទៀត)`}
          </button>
        </div>
      )}
    </div>
  );
}
