import type { ReactNode } from "react";

export function BookCatalogResults({ children, pagination }: {
  children: ReactNode;
  pagination: ReactNode;
  count?: number;
  current?: number;
  pageSize?: number;
  maxPageSize?: number;
}) {
  return (
    <div className="book-catalog-results">
      <div className="catalog-results">{children}</div>
      {pagination}
    </div>
  );
}
