
import Link from "next/link";
import {
  fetchHealth,
  fetchMatches,
  fetchCompetitions,
} from "@/lib/api";
import { MatchCard } from "@/components/MatchCard";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  let health: any = null;
  let matches: any = { items: [], total: 0 };
  let competitions: any[] = [];
  let error: string | null = null;

  try {
    [health, matches, competitions] = await Promise.all([
      fetchHealth(),
      fetchMatches({ page: 1, page_size: 8 }),
      fetchCompetitions(),
    ]);
  } catch (e: any) {
    error = e.message || "Could not reach API. Start the backend on port 8000.";
  }

  return (
    <div className="w-full min-w-0 space-y-7 sm:space-y-8">
      <section className="flex min-w-0 flex-col justify-between gap-4 md:flex-row md:items-end">
        <div className="min-w-0">
          <h1 className="break-words text-2xl font-bold tracking-tight sm:text-3xl">
            Football Intelligence
          </h1>
          <p className="mt-1 text-sm leading-relaxed text-gray-400 sm:text-base">
            Transparent AI analysis powered by real historical match data
          </p>
        </div>

        {health && (
          <div className="card w-full min-w-0 space-y-1 text-sm md:w-auto md:min-w-[220px]">
            <div className="flex items-center gap-2">
              <span className="h-2 w-2 shrink-0 animate-pulse rounded-full bg-emerald-400" />
              <span className="font-medium text-emerald-400">API Online</span>
            </div>
            <div className="text-gray-400">
              {health.matches_loaded?.toLocaleString()} matches
            </div>
            <div className="break-words text-xs text-gray-500">
              {health.data_date_range}
            </div>
          </div>
        )}
      </section>

      {error && (
        <div className="card break-words border-amber-700/50 bg-amber-950/30 text-amber-200">
          <p className="font-medium">Backend not reachable</p>
          <p className="mt-1 text-sm">{error}</p>
          <p className="mt-2 text-sm text-amber-300/80">
            Run:{" "}
            <code className="break-all rounded bg-black/30 px-1">
              .\scripts\start.ps1
            </code>{" "}
            or start the API manually.
          </p>
        </div>
      )}

      <section className="min-w-0">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-semibold sm:text-xl">Recent Matches</h2>
          <Link
            href="/matches"
            className="shrink-0 text-sm text-brand-400 hover:underline"
          >
            View all →
          </Link>
        </div>

        <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {matches.items?.map((m: any) => (
            <MatchCard key={m.match_id} match={m} />
          ))}

          {!matches.items?.length && !error && (
            <p className="col-span-full text-sm text-gray-500">
              No matches loaded.
            </p>
          )}
        </div>
      </section>

      <section className="min-w-0">
        <h2 className="mb-4 text-lg font-semibold sm:text-xl">
          Competitions
        </h2>

        <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {competitions.map((c: any) => (
            <Link
              key={c.competition_id}
              href={`/matches?competition=${encodeURIComponent(c.competition_name)}`}
              className="card min-w-0 break-words transition hover:border-brand-600/50"
            >
              <div className="font-medium">{c.competition_name}</div>
              <div className="text-sm text-gray-400">{c.country}</div>
            </Link>
          ))}
        </div>
      </section>

      <section className="card min-w-0 border-brand-800/40">
        <h2 className="mb-2 text-lg font-semibold">About the AI</h2>
        <p className="text-sm leading-relaxed text-gray-400">
          Predictions are generated from statistical models trained on
          historical results and team form. Every prediction includes model
          version, supporting stats, and confidence notes. This platform never
          guarantees outcomes and does not facilitate betting.
        </p>
      </section>
    </div>
  );
}
