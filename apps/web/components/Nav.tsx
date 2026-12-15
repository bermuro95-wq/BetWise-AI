
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

const links = [
  { href: "/", label: "Dashboard" },
  { href: "/matches", label: "Match Center" },
  { href: "/predictions", label: "AI Predictions" },
  { href: "/performance", label: "Model Performance" },
  { href: "/about", label: "About" },
];

export function Nav() {
  const pathname = usePathname();
  const [isOpen, setIsOpen] = useState(false);

  // Close the mobile menu whenever the page changes.
  useEffect(() => {
    setIsOpen(false);
  }, [pathname]);

  return (
    <header className="sticky top-0 z-50 border-b border-gray-800 bg-pitch-900/95 backdrop-blur">
      <div className="mx-auto flex min-h-14 max-w-7xl items-center justify-between gap-3 px-4 sm:px-6 lg:px-8">
        <Link
          href="/"
          onClick={() => setIsOpen(false)}
          className="flex shrink-0 items-center gap-2 text-lg font-bold tracking-tight"
        >
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-sm">
            BW
          </span>
          <span>
            BetWise <span className="text-brand-400">AI</span>
          </span>
        </Link>

        {/* Desktop navigation */}
        <nav className="hidden items-center gap-5 text-sm lg:flex">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="whitespace-nowrap text-gray-300 transition hover:text-white"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="hidden shrink-0 text-xs text-gray-400 sm:block">
          EN · አማ · Om
        </div>

        {/* Mobile navigation */}
        <div className="relative lg:hidden">
          <button
            type="button"
            onClick={() => setIsOpen((previous) => !previous)}
            aria-expanded={isOpen}
            aria-controls="mobile-navigation"
            className="flex min-h-10 items-center gap-2 rounded-lg border border-gray-700 px-3 text-sm text-gray-200 transition hover:bg-gray-800"
          >
            <span className="text-lg" aria-hidden="true">
              {isOpen ? "×" : "☰"}
            </span>
            <span>{isOpen ? "Close" : "Menu"}</span>
          </button>

          {isOpen && (
            <nav
              id="mobile-navigation"
              className="absolute right-0 top-full z-50 mt-2 w-64 max-w-[calc(100vw-2rem)] rounded-xl border border-gray-700 bg-pitch-900 p-2 shadow-2xl"
            >
              {links.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setIsOpen(false)}
                  className={`block rounded-lg px-4 py-3 text-sm transition hover:bg-gray-800 hover:text-white ${
                    pathname === link.href
                      ? "bg-gray-800 text-white"
                      : "text-gray-200"
                  }`}
                >
                  {link.label}
                </Link>
              ))}

              <div className="border-t border-gray-700 px-4 py-3 text-xs text-gray-400">
                EN · አማ · Om
              </div>
            </nav>
          )}
        </div>
      </div>
    </header>
  );
}
