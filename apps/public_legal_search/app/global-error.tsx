"use client";

import ErrorPage from "./error";
import "@fontsource/noto-sans-khmer/khmer-400.css";
import "@fontsource/noto-sans-khmer/khmer-700.css";
import "./globals.css";

export default function GlobalError({ reset }: { reset: () => void }) {
  return (
    <html lang="km">
      <body>
        <main className="container"><ErrorPage reset={reset} /></main>
      </body>
    </html>
  );
}
