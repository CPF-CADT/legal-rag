"use client";

import { useRouter } from "next/navigation";
import { khmerNumber } from "./library";

export function PageSizeSelect({
  pathname,
  filters = {},
  value,
  options,
  includeAll = false,
  label = "បង្ហាញ",
}: {
  pathname: string;
  filters?: Record<string, string>;
  value: string;
  options: number[];
  includeAll?: boolean;
  label?: string;
}) {
  const router = useRouter();

  const handleChange = (nextSize: string) => {
    const params = new URLSearchParams(filters);
    params.set("size", nextSize);
    params.delete("page");
    router.push(`${pathname}?${params.toString()}`);
  };

  return (
    <label className="page-size-select">
      <span>{label}</span>
      <select
        name="size"
        value={value}
        onChange={(event) => handleChange(event.target.value)}
        aria-label={label}
      >
        {options.map((size) => (
          <option key={size} value={String(size)}>
            {khmerNumber(size)} / ទំព័រ
          </option>
        ))}
        {includeAll && <option value="all">ទាំងអស់</option>}
      </select>
    </label>
  );
}
