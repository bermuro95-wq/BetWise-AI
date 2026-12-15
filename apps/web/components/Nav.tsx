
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
    <header className="border-b border-gray-800 bg-pitch-900/80 backdrop-blur sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-14 flex items-center justify-between">
        <Link
          href="/"
          className="flex items-center gap-2 font-bold text-lg tracking-tight"
        >
          <span className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-center text-sm">
            BW
          </span>
          BetWise <span className="text-brand-400">AI</span>
        </Link>

        <nav className="hidden md:flex items-center gap-6 text-sm">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="text-gray-300 hover:text-white transition"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="text-xs text-gray-500 hidden sm:block">
          EN · አማ · Om
        </div>
      </div>
    </header>
  );
}
