"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { useRouter } from "next/navigation";

export function BookCatalogResults({ children, pagination, count, current, pageSize, maxPageSize }: {
  children: ReactNode;
  pagination: ReactNode;
  count: number;
  current: number;
  pageSize: number;
  maxPageSize: number;
}) {
  const areaRef = useRef<HTMLDivElement>(null);
  const router = useRouter();

  useEffect(() => {
    const area = areaRef.current;
    const results = area?.firstElementChild;
    const grid = results?.querySelector(".books-grid");
    if (!area || !results || !grid) return;

    const { pathname, search } = window.location;
    let resizeTimer: number;

    function fitBooks() {
      if (!area || !results || !grid || window.location.search !== search || window.location.pathname !== pathname) return;

      const layout = getComputedStyle(area);
      const resultStyle = getComputedStyle(results);
      const gridStyle = getComputedStyle(grid);
      const columns = gridStyle.gridTemplateColumns.split(" ").length;
      const rowHeight = parseFloat(gridStyle.getPropertyValue("--book-row-height"));
      const rowGap = parseFloat(gridStyle.rowGap);
      const height = area.clientHeight - parseFloat(resultStyle.paddingTop) - parseFloat(resultStyle.paddingBottom);
      const capacity = (available: number) => Math.min(maxPageSize, columns * Math.max(1,
        Math.floor((available + rowGap) / (rowHeight + rowGap))));

      const nextSize = count <= capacity(height) ? capacity(height) :
        capacity(height - parseFloat(layout.getPropertyValue("--catalog-pagination-height")) - parseFloat(layout.rowGap));
      if (Math.min(nextSize, count) === Math.min(pageSize, count)) return;

      const params = new URLSearchParams(search);
      const firstBook = (current - 1) * pageSize;
      const nextPage = Math.floor(firstBook / nextSize) + 1;
      params.set("size", String(nextSize));
      if (nextPage === 1) params.delete("page");
      else params.set("page", String(nextPage));
      router.replace(`${pathname}?${params}`, { scroll: false });
    }

    const observer = new ResizeObserver(() => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(fitBooks, 120);
    });
    observer.observe(area);
    return () => {
      observer.disconnect();
      window.clearTimeout(resizeTimer);
    };
  }, [count, current, pageSize, maxPageSize, router]);

  return (
    <div className="book-catalog-results" ref={areaRef}>
      <div className="catalog-results">{children}</div>
      {pagination}
    </div>
  );
}
