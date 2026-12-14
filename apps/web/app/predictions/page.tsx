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
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">AI Prediction Center</h1>
        <p className="text-gray-400 text-sm mt-1">
          Select a match to view transparent model probabilities and supporting statistics.
        </p>
      </div>
      <div className="card border-amber-800/40 text-sm text-amber-200/90">
        Current model: <strong>baseline-v0.1</strong> — statistical heuristic using recent form.
        A trained Logistic Regression model can be produced via services/ml-engine/train_baseline.py.
        Predictions are informational only.
      </div>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {items.map((m) => (
          <Link key={m.match_id} href={`/matches/${m.match_id}`} className="card hover:border-brand-600/40 transition">
            <div className="text-xs text-gray-500 mb-1">{m.competition_name} · {m.match_date}</div>
            <div className="font-medium">{m.home_team} vs {m.away_team}</div>
            <div className="text-brand-400 text-sm mt-2">View prediction →</div>
          </Link>
        ))}
        {!items.length && <p className="text-gray-500">Start the API to load matches.</p>}
      </div>
    </div>
  );
}
