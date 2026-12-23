import { NextResponse } from "next/server";
import { searchArticles, summarizeArticle } from "@/server/library";

const DEFAULT_LIMIT = 20;
const MAX_LIMIT = 50;
const MAX_OFFSET = 500;

export function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const query = (searchParams.get("q") ?? "").trim().slice(0, 180);
  if (!query) return NextResponse.json({ items: [], total: 0 });

  const parsedOffset = Number(searchParams.get("offset") ?? 0);
  const offset = Number.isSafeInteger(parsedOffset) && parsedOffset >= 0
    ? Math.min(parsedOffset, MAX_OFFSET)
    : 0;

  const parsedLimit = Number(searchParams.get("limit") ?? DEFAULT_LIMIT);
  const limit = Number.isSafeInteger(parsedLimit) && parsedLimit > 0 ? Math.min(parsedLimit, MAX_LIMIT) : DEFAULT_LIMIT;

  const matches = searchArticles(query, offset + limit);
  const items = matches.slice(offset, offset + limit).map(summarizeArticle);

  return NextResponse.json({ items, total: matches.length });
}
