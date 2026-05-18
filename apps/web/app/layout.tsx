import "./globals.css";
import Link from "next/link";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "FinSage AI",
  description: "Multi-agent financial risk intelligence",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <nav
          style={{
            borderBottom: "1px solid var(--border)",
            padding: "0.75rem 1.5rem",
            display: "flex",
            gap: "1.25rem",
            fontSize: "0.9rem",
          }}
        >
          <Link href="/">Risk queue</Link>
          <Link href="/policies">Policies</Link>
        </nav>
        {children}
      </body>
    </html>
  );
}
