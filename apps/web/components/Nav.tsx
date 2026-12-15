
import Link from "next/link";

const links = [
  { href: "/", label: "Dashboard" },
  { href: "/matches", label: "Match Center" },
  { href: "/predictions", label: "AI Predictions" },
  { href: "/performance", label: "Model Performance" },
  { href: "/about", label: "About" },
];

export function Nav() {
  return (
    <header className="sticky top-0 z-50 border-b border-gray-800 bg-pitch-900/95 backdrop-blur">
      <div className="mx-auto flex min-h-14 max-w-7xl items-center justify-between gap-3 px-4 sm:px-6 lg:px-8">
        <Link
          href="/"
          className="flex shrink-0 items-center gap-2 font-bold text-lg tracking-tight"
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
        <details className="relative lg:hidden">
          <summary className="flex min-h-10 cursor-pointer list-none items-center gap-2 rounded-lg border border-gray-700 px-3 text-sm text-gray-200 hover:bg-gray-800 [&::-webkit-details-marker]:hidden">
            <span className="text-lg" aria-hidden="true">☰</span>
            <span>Menu</span>
          </summary>

          <nav className="absolute right-0 top-full mt-2 w-64 max-w-[calc(100vw-2rem)] rounded-xl border border-gray-700 bg-pitch-900 p-2 shadow-2xl">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="block rounded-lg px-4 py-3 text-sm text-gray-200 transition hover:bg-gray-800 hover:text-white"
              >
                {link.label}
              </Link>
            ))}
            <div className="border-t border-gray-700 px-4 py-3 text-xs text-gray-400">
              EN · አማ · Om
            </div>
          </nav>
        </details>
      </div>
    </header>
  );
}
