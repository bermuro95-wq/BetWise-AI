import type { Metadata } from "next";
import "./globals.css";
import { Nav } from "@/components/Nav";

export const metadata: Metadata = {
  title: "BetWise AI — Football Intelligence",
  description: "AI-powered football analytics and transparent match predictions",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased">
        <Nav />
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">{children}</main>
        <footer className="border-t border-gray-800 mt-12 py-6 text-center text-sm text-gray-500">
          BetWise AI · Informational analytics only · No betting or gambling features
        </footer>
      </body>
    </html>
  );
}
