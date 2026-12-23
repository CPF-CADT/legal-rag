import type { MetadataRoute } from "next";
import { listArticleSitemapEntries, listBooks } from "@/server/library";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://khmer-legal.netlify.app";

export const dynamic = "force-dynamic";

function parseDate(value: string): Date | undefined {
  if (!value) return undefined;
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? undefined : parsed;
}

export default function sitemap(): MetadataRoute.Sitemap {
  const books = listBooks();
  const bookEntries: MetadataRoute.Sitemap = books.map((book) => ({
    url: `${SITE_URL}/books/${encodeURIComponent(book.id)}`,
    lastModified: parseDate(book.publicationDate),
    changeFrequency: "monthly",
    priority: 0.8,
  }));

  const articleEntries: MetadataRoute.Sitemap = listArticleSitemapEntries().map(({ id, publicationDate }) => ({
    url: `${SITE_URL}/articles/${encodeURIComponent(id)}`,
    lastModified: parseDate(publicationDate),
    changeFrequency: "monthly",
    priority: 0.6,
  }));

  return [
    {
      url: SITE_URL,
      changeFrequency: "weekly",
      priority: 1,
    },
    ...bookEntries,
    ...articleEntries,
  ];
}
