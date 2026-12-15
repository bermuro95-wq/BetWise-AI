
import Link from "next/link";
import { fetchHealth, fetchMatches, fetchCompetitions } from "@/lib/api";
import { MatchCard } from "@/components/MatchCard";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  let health: any = null;
  let matches: any = { items: [], total: 0 };
  let competitions: any[] = [];
  let error: string | null = null;

  try {
    const results = await Promise.allSettled([
      fetchHealth(),
      fetchMatches({ page: 1, page_size: 8 }),
      fetchCompetitions(),
    ]);

    if (results[0].status === "fulfilled") {
      health = results[0].value;
    }

    if (results[1].status === "fulfilled") {
      matches = results[1].value;
    }

    if (results[2].status === "fulfilled") {
      competitions = results[2].value;
    }

    if (results.every((result) => result.status === "rejected")) {
      error = "Unable to connect to the BetWise AI services.";
    }
  } catch {
    error = "Something went wrong while loading dashboard data.";
  }

  const totalMatches = matches.total ?? health?.matches_loaded ?? 0;
  const totalTeams = health?.teams_loaded ?? 0;
  const totalCompetitions =
    competitions.length || health?.competitions_loaded || 0;

  return (
    <div className="w-full min-w-0 space-y-7 pb-10 sm:space-y-8">
      {/* HERO */}
      <section className="relative min-w-0 overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br from-slate-900 via-slate-900 to-blue-950 p-5 sm:rounded-3xl sm:p-9">
        <div className="pointer-events-none absolute -right-16 -top-20 h-72 w-72 rounded-full bg-blue-500/10 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-emerald-500/10 blur-3xl" />

        <div className="relative z-10 max-w-3xl">
          <div className="mb-5 inline-flex max-w-full items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1.5 text-xs font-medium text-emerald-300">
            <span className="h-2 w-2 shrink-0 animate-pulse rounded-full bg-emerald-400" />
            Football data platform
          </div>

          <h1 className="break-words text-3xl font-black tracking-tight text-white sm:text-5xl">
            Understand the game.
            <span className="mt-1 block text-blue-400">
              Go beyond the score.
            </span>
          </h1>

          <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-300 sm:mt-5 sm:text-base">
            Explore football history, compare team performances, and discover
            meaningful patterns through transparent data-driven analysis.
          </p>

          <div className="mt-6 flex flex-col gap-3 sm:mt-7 sm:flex-row sm:flex-wrap">
            <Link
              href="/matches"
              className="inline-flex min-h-11 items-center justify-center rounded-xl bg-blue-600 px-5 py-3 text-center text-sm font-semibold text-white transition hover:bg-blue-500"
            >
              Explore matches →
            </Link>

            <Link
              href="/predictions"
              className="inline-flex min-h-11 items-center justify-center rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-center text-sm font-semibold text-white transition hover:bg-white/10"
            >
              Prediction center
            </Link>
          </div>
        </div>

        <div className="relative z-10 mt-7 flex flex-wrap items-center gap-x-4 gap-y-2 border-t border-white/10 pt-5 text-xs text-slate-400 sm:mt-8 sm:gap-x-5">
          <span>Historical football data</span>
          <span aria-hidden="true">•</span>
          <span>Statistical analysis</span>
          <span aria-hidden="true">•</span>
          <span>Transparent methodology</span>
        </div>
      </section>

      {/* ERROR */}
      {error && (
        <section className="min-w-0 rounded-2xl border border-amber-700/40 bg-amber-950/20 p-4 text-amber-200">
          <h2 className="font-semibold">
            Some dashboard data is unavailable
          </h2>
          <p className="mt-1 break-words text-sm">{error}</p>
          <p className="mt-2 text-xs text-amber-200/70">
            Check that the FastAPI backend is running on port 8000.
          </p>
        </section>
      )}

      {/* STATISTICS */}
      <section className="min-w-0">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div className="min-w-0">
            <h2 className="text-lg font-bold text-white">Data overview</h2>
            <p className="mt-1 text-xs text-slate-400">
              Historical dataset currently available
            </p>
          </div>

          {health && (
            <span className="flex shrink-0 items-center gap-2 text-xs text-emerald-400">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              API online
            </span>
          )}
        </div>

        <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-3">
          <div className="min-w-0 rounded-2xl border border-white/10 bg-slate-900/80 p-4 sm:p-5">
            <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Historical matches
            </p>
            <p className="mt-3 break-words text-3xl font-black text-white">
              {totalMatches.toLocaleString()}
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Match records available
            </p>
          </div>

          <div className="min-w-0 rounded-2xl border border-white/10 bg-slate-900/80 p-4 sm:p-5">
            <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Teams
            </p>
            <p className="mt-3 break-words text-3xl font-black text-white">
              {totalTeams.toLocaleString()}
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Teams in the current dataset
            </p>
          </div>

          <div className="min-w-0 rounded-2xl border border-white/10 bg-slate-900/80 p-4 sm:p-5">
            <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Competitions
            </p>
            <p className="mt-3 break-words text-3xl font-black text-white">
              {totalCompetitions.toLocaleString()}
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Football competitions
            </p>
          </div>
        </div>

        {health?.data_date_range && (
          <p className="mt-3 break-words text-xs text-slate-500">
            Dataset date range: {health.data_date_range}
          </p>
        )}
      </section>

      {/* RECENT MATCHES */}
      <section className="min-w-0">
        <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
          <div className="min-w-0">
            <h2 className="text-xl font-bold text-white">Recent matches</h2>
            <p className="mt-1 text-sm text-slate-400">
              Explore matches from the historical database.
            </p>
          </div>

          <Link
            href="/matches"
            className="shrink-0 text-sm font-semibold text-blue-400 hover:text-blue-300"
          >
            View all →
          </Link>
        </div>

        {matches.items?.length > 0 ? (
          <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {matches.items.map((match: any) => (
              <MatchCard key={match.match_id} match={match} />
            ))}
          </div>
        ) : (
          <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-6 text-center sm:p-8">
            <p className="font-medium text-slate-300">
              No match records available.
            </p>
            <p className="mt-2 text-sm text-slate-500">
              Check the backend connection and match database.
            </p>
          </div>
        )}
      </section>

      {/* COMPETITIONS */}
      <section className="min-w-0">
        <div className="mb-5">
          <h2 className="text-xl font-bold text-white">
            Explore competitions
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Browse the leagues included in the historical dataset.
          </p>
        </div>

        <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {competitions.map((competition: any) => (
            <Link
              key={competition.competition_id}
              href={`/matches?competition=${encodeURIComponent(
                competition.competition_name
              )}`}
              className="group min-w-0 rounded-2xl border border-white/10 bg-slate-900/70 p-4 transition hover:border-blue-500/50 hover:bg-slate-900 sm:p-5 sm:hover:-translate-y-1"
            >
              <div className="flex min-w-0 items-center justify-between gap-3">
                <div className="min-w-0">
                  <h3 className="break-words font-semibold text-white transition group-hover:text-blue-400">
                    {competition.competition_name}
                  </h3>
                  <p className="mt-1 text-xs text-slate-400">
                    {competition.country}
                  </p>
                </div>
                <span className="shrink-0 text-xl text-slate-500 transition group-hover:translate-x-1 group-hover:text-blue-400">
                  →
                </span>
              </div>
            </Link>
          ))}

          {!competitions.length && (
            <p className="text-sm text-slate-500">
              Competition information is currently unavailable.
            </p>
          )}
        </div>
      </section>

      {/* PLATFORM INFORMATION */}
      <section className="min-w-0 rounded-2xl border border-blue-500/20 bg-gradient-to-r from-blue-950/50 to-slate-900 p-5 sm:p-6">
        <div className="max-w-3xl">
          <p className="text-xs font-semibold uppercase tracking-widest text-blue-400">
            About BetWise AI
          </p>

          <h2 className="mt-3 text-xl font-bold text-white">
            Football intelligence built on data.
          </h2>

          <p className="mt-3 text-sm leading-7 text-slate-300">
            BetWise AI is an informational football analytics platform.
            It organizes historical match results, team statistics, and
            performance indicators to support better understanding of football.
            Future AI predictions will be presented with transparent model
            information and uncertainty estimates when validated models are ready.
          </p>

          <p className="mt-4 text-xs leading-relaxed text-slate-400">
            Informational analytics only. No betting transactions,
            gambling services, or guaranteed outcomes.
          </p>
        </div>
      </section>
    </div>
  );
}
