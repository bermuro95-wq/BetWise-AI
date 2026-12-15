
import type { Metadata, Viewport } from "next";
import "./globals.css";
import { Nav } from "@/components/Nav";

export const metadata: Metadata = {
  title: "BetWise AI — Football Intelligence",
  description:
    "AI-powered football analytics and transparent match predictions",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased">
        <Nav />

        <main className="mx-auto w-full max-w-7xl px-4 py-5 sm:px-6 sm:py-6 lg:px-8">
          {children}
        </main>

        <footer className="mt-12 border-t border-gray-800 px-4 py-6 text-center text-xs text-gray-500 sm:text-sm">
          BetWise AI · Informational analytics only · No betting or gambling features
        </footer>
      </body>
    </html>
  );
}
