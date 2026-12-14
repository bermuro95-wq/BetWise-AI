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
    [health, matches, competitions] = await Promise.all([
      fetchHealth(),
      fetchMatches({ page: 1, page_size: 8 }),
      fetchCompetitions(),
    ]);
  } catch (e: any) {
    error = e.message || "Could not reach API. Start the backend on port 8000.";
  }

  return (
    <div className="space-y-8">
      <section className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Football Intelligence</h1>
          <p className="text-gray-400 mt-1">
            Transparent AI analysis powered by real historical match data
          </p>
        </div>
        {health && (
          <div className="card text-sm space-y-1 min-w-[220px]">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-emerald-400 font-medium">API Online</span>
            </div>
            <div className="text-gray-400">{health.matches_loaded?.toLocaleString()} matches</div>
            <div className="text-gray-500 text-xs">{health.data_date_range}</div>
          </div>
        )}
      </section>

      {error && (
        <div className="card border-amber-700/50 bg-amber-950/30 text-amber-200">
          <p className="font-medium">Backend not reachable</p>
          <p className="text-sm mt-1">{error}</p>
          <p className="text-sm mt-2 text-amber-300/80">
            Run: <code className="bg-black/30 px-1 rounded">.\scripts\start.ps1</code> or start the API manually.
          </p>
        </div>
      )}

      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold">Recent Matches</h2>
          <Link href="/matches" className="text-brand-400 text-sm hover:underline">
            View all →
          </Link>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {matches.items?.map((m: any) => (
            <MatchCard key={m.match_id} match={m} />
          ))}
          {!matches.items?.length && !error && (
            <p className="text-gray-500 col-span-full">No matches loaded.</p>
          )}
        </div>
      </section>

      <section>
        <h2 className="text-xl font-semibold mb-4">Competitions</h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {competitions.map((c: any) => (
            <Link
              key={c.competition_id}
              href={`/matches?competition=${encodeURIComponent(c.competition_name)}`}
              className="card hover:border-brand-600/50 transition"
            >
              <div className="font-medium">{c.competition_name}</div>
              <div className="text-sm text-gray-400">{c.country}</div>
            </Link>
          ))}
        </div>
      </section>

      <section className="card border-brand-800/40">
        <h2 className="text-lg font-semibold mb-2">About the AI</h2>
        <p className="text-gray-400 text-sm leading-relaxed">
          Predictions are generated from statistical models trained on historical results and team form.
          Every prediction includes model version, supporting stats, and confidence notes.
          This platform never guarantees outcomes and does not facilitate betting.
        </p>
      </section>
    </div>
  );
}
