"use client";

import { useEffect, useRef, type ReactNode } from "react";

export function BookCatalogResults({ children, pagination, current }: {
  children: ReactNode;
  pagination: ReactNode;
  count: number;
  current: number;
  pageSize: number;
  maxPageSize: number;
}) {
  const resultsRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (resultsRef.current) {
      resultsRef.current.scrollTop = 0;
    }
  }, [current]);

  return (
    <div className="book-catalog-results">
      <div className="catalog-results" ref={resultsRef}>{children}</div>
      {pagination}
    </div>
  );
}
