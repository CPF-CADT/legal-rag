import type { ReactNode } from "react";
import Script from "next/script";
import "@fontsource/noto-sans-khmer/khmer-400.css";
import "@fontsource/noto-sans-khmer/khmer-700.css";
import { khmerNumber } from "@/components/library";
import { librarySummary } from "@/server/library";
import "./globals.css";

const GA_MEASUREMENT_ID = "G-M4G161DKZ3";
const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://khmer-legal.netlify.app";

export const metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: "បណ្ណាល័យសៀវភៅច្បាប់", template: "%s | បណ្ណាល័យសៀវភៅច្បាប់" },
  description: "ស្វែងរក និងអានមាត្រានៃច្បាប់កម្ពុជា។",
  openGraph: {
    type: "website",
    locale: "km_KH",
    siteName: "បណ្ណាល័យសៀវភៅច្បាប់",
    title: "បណ្ណាល័យសៀវភៅច្បាប់",
    description: "ស្វែងរក និងអានមាត្រានៃច្បាប់កម្ពុជា។",
    url: SITE_URL,
  },
  verification: {
    google: "6_rLIXGLYoCTHyACZpchBD7-nvLvWfQp6pkQbF2RNbU",
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  const { bookCount, articleCount } = librarySummary();
  return (
    <html lang="km">
      <body suppressHydrationWarning>
        <header className="topbar">
          <div className="topbar-inner">
            <a href="/" className="brand" aria-label="ទំព័រដើមបណ្ណាល័យសៀវភៅច្បាប់">
              <span className="brand-mark" aria-hidden="true">⚖</span>
              <span><strong>បណ្ណាល័យច្បាប់</strong><small>សម្រាប់សាធារណជន</small></span>
            </a>
            <a className="chat-nav" href="/chat">សួរជំនួយការ</a>
            <span className="catalog-stat">{khmerNumber(bookCount)} សៀវភៅ · {khmerNumber(articleCount)} មាត្រា</span>
          </div>
        </header>
        <main className="container">
          {children}
        </main>
        <Script
          src={`https://www.googletagmanager.com/gtag/js?id=${GA_MEASUREMENT_ID}`}
          strategy="afterInteractive"
        />
        <Script id="google-analytics" strategy="afterInteractive">
          {`
            window.dataLayer = window.dataLayer || [];
            function gtag(){dataLayer.push(arguments);}
            gtag('js', new Date());
            gtag('config', '${GA_MEASUREMENT_ID}');
          `}
        </Script>
      </body>
    </html>
  );
}
