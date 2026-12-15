
import Link from "next/link";
import { fetchMatches } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function PredictionsPage() {
  let items: any[] = [];

  try {
    const data = await fetchMatches({ page: 1, page_size: 12 });
    items = data.items || [];
  } catch {
    /* handled below */
  }

  return (
    <div className="min-w-0 space-y-5 sm:space-y-6">
      <div className="min-w-0">
        <h1 className="text-xl font-bold sm:text-2xl">
          AI Prediction Center
        </h1>

        <p className="mt-2 text-sm leading-6 text-gray-400">
          Select a match to view transparent model probabilities and
          supporting statistics.
        </p>
      </div>

      <div className="card min-w-0 border-amber-800/40 text-sm leading-6 text-amber-200/90">
        <p>
          Current model: <strong>baseline-v0.1</strong> — statistical
          heuristic using recent form.
        </p>

        <p className="mt-2 break-words text-xs leading-5 text-amber-100/70 sm:text-sm">
          A trained Logistic Regression model can be produced via
          services/ml-engine/train_baseline.py.
        </p>

        <p className="mt-2 text-xs text-amber-100/70">
          Predictions are informational only.
        </p>
      </div>

      <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {items.map((m) => (
          <Link
            key={m.match_id}
            href={`/matches/${m.match_id}`}
            className="card min-w-0 overflow-hidden transition hover:border-brand-600/40"
          >
            <div className="mb-2 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-gray-500">
              <span className="min-w-0 break-words">
                {m.competition_name || "Football match"}
              </span>

              <span aria-hidden="true">·</span>

              <span className="shrink-0">
                {m.match_date || "Date unavailable"}
              </span>
            </div>

            <div className="break-words text-sm font-medium leading-6 sm:text-base">
              {m.home_team} vs {m.away_team}
            </div>

            <div className="mt-3 text-sm font-medium text-brand-400">
              View prediction →
            </div>
          </Link>
        ))}

        {!items.length && (
          <p className="col-span-full rounded-xl border border-white/10 p-4 text-sm text-gray-500">
            Start the API to load matches.
          </p>
        )}
      </div>
    </div>
  );
}
