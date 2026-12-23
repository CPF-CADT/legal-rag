import type { ReactNode } from "react";
import "@fontsource/noto-sans-khmer/khmer-400.css";
import "@fontsource/noto-sans-khmer/khmer-700.css";
import { khmerNumber } from "@/components/library";
import { librarySummary } from "@/server/library";
import "./globals.css";

export const metadata = {
  title: { default: "បណ្ណាល័យសៀវភៅច្បាប់", template: "%s | បណ្ណាល័យសៀវភៅច្បាប់" },
  description: "ស្វែងរក និងអានមាត្រានៃច្បាប់កម្ពុជា។",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  const { bookCount, articleCount, isSample } = librarySummary();
  return (
    <html lang="km">
      <body>
        <header className="topbar">
          <div className="topbar-inner">
            <a href="/" className="brand" aria-label="ទំព័រដើមបណ្ណាល័យសៀវភៅច្បាប់">
              <span className="brand-mark" aria-hidden="true">⚖</span>
              <span><strong>បណ្ណាល័យច្បាប់</strong><small>សម្រាប់សាធារណជន</small></span>
            </a>
            <span className="catalog-stat">{khmerNumber(bookCount)} សៀវភៅ · {khmerNumber(articleCount)} មាត្រា</span>
          </div>
        </header>
        <main className="container">
          {isSample && <p className="sample-notice"><strong>បណ្ណាល័យសាកល្បង</strong><span>អត្ថបទគំរូទាំងនេះត្រូវបានបង្កើតសម្រាប់សាកល្បងការស្វែងរក និងការអាន។</span></p>}
          {children}
        </main>
      </body>
    </html>
  );
}
