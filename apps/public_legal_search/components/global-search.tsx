"use client";

import { useState } from "react";
import { usePathname, useSearchParams } from "next/navigation";

type SearchType = "article" | "book";
const exampleQueries = [
  "តើការទិញទ្រព្យសម្បត្តិដោយដឹងថាបានមកពីអំពើចោរកម្មជាបទល្មើសអ្វី?",
  "ពាណិជ្ជកម្ម",
  "ហិរញ្ញវត្ថុ",
];

function SearchForm({ initialType, query, hero }: { initialType: SearchType; query: string; hero: boolean }) {
  const [type, setType] = useState(initialType);
  const byBook = type === "book";

  const queryControls = (
    <>
      <label className="sr-only" htmlFor="global-query">{byBook ? "ស្វែងរកសៀវភៅ" : "ស្វែងរកមាត្រាច្បាប់"}</label>
      <input type="search" id="global-query" name="q" defaultValue={query} maxLength={180}
        placeholder={byBook ? "ចំណងជើង ឬលេខសម្គាល់សៀវភៅ…" : "សួរសំណួរ ពាក្យគន្លឹះ ឬលេខមាត្រា…"} />
      <button className="button primary" type="submit">ស្វែងរក</button>
      <button className="button secondary ask-assistant" type="submit" formAction="/chat">សួរជំនួយការ</button>
    </>
  );

  if (hero) {
    return (
      <form className="hero-search" action="/search" role="search">
        <fieldset className="search-modes">
          <legend className="sr-only">ប្រភេទការស្វែងរក</legend>
          <label><input className="sr-only" type="radio" name="type" value="article" checked={!byBook}
            onChange={() => setType("article")} />រកតាមមាត្រា</label>
          <label><input className="sr-only" type="radio" name="type" value="book" checked={byBook}
            onChange={() => setType("book")} />រកតាមសៀវភៅ</label>
        </fieldset>
        <div className="global-search">{queryControls}</div>
        <div className="search-examples">
          <span>ឧទាហរណ៍</span>
          {exampleQueries.map((q) => <a key={q} href={`/search?${new URLSearchParams({ type, q })}`}>{q}</a>)}
        </div>
      </form>
    );
  }

  return (
    <form className="global-search" action="/search" role="search">
      <label className="sr-only" htmlFor="search-type">ប្រភេទការស្វែងរក</label>
      <select id="search-type" name="type" value={type}
        onChange={(event) => setType(event.target.value === "book" ? "book" : "article")}>
        <option value="article">មាត្រា</option>
        <option value="book">សៀវភៅ</option>
      </select>
      {queryControls}
    </form>
  );
}

export default function GlobalSearch({ hero = false }: { hero?: boolean }) {
  const pathname = usePathname();
  const params = useSearchParams();
  const rawQuery = params.getAll("q");
  const query = (pathname === "/search" || pathname === "/") && rawQuery.length === 1
    ? rawQuery[0].trim().slice(0, pathname === "/" ? 120 : 180)
    : "";
  const types = params.getAll("type");
  const byBook = pathname === "/search" ? types.length === 1 && types[0] === "book" : pathname === "/" && Boolean(query);
  const type = byBook ? "book" : "article";

  return <SearchForm key={JSON.stringify([type, query])} initialType={type} query={query} hero={hero} />;
}
