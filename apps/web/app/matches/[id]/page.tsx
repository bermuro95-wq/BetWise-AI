
import Link from "next/link";
import { fetchMatch, fetchPrediction } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function MatchDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  // Next.js 16: dynamic route parameters must be awaited.
  const { id } = await params;

  let match: any = null;
  let prediction: any = null;
  let error: string | null = null;

  try {
    match = await fetchMatch(id);

    try {
      prediction = await fetchPrediction(id);
    } catch {
      // A prediction is optional.
    }
  } catch (err: unknown) {
    error =
      err instanceof Error ? err.message : "Unable to load match details.";
  }

  if (error || !match) {
    return (
      <div className="space-y-4">
        <Link
          href="/matches"
          className="text-sm text-brand-400 hover:text-brand-300"
        >
          ← Back to matches
        </Link>

        <div className="card">
          <h1 className="text-xl font-bold">Match not found</h1>
          <p className="mt-2 text-sm text-amber-200">
            {error || "This match could not be found."}
          </p>
          <p className="mt-2 text-xs text-slate-400">
            Match ID: {id}
          </p>
        </div>
      </div>
    );
  }

  const date = match.match_date
    ? new Date(match.match_date).toLocaleDateString("en-GB", {
        day: "numeric",
        month: "long",
        year: "numeric",
        timeZone: "UTC",
      })
    : "Date unavailable";

  const statistics = [
    ["Shots", match.home_shots, match.away_shots],
    [
      "Shots on target",
      match.home_shots_on_target,
      match.away_shots_on_target,
    ],
    ["Corners", match.home_corners, match.away_corners],
    ["Yellow cards", match.home_yellow, match.away_yellow],
    ["Red cards", match.home_red, match.away_red],
  ];

  return (
    <div className="space-y-6">
      <Link
        href="/matches"
        className="text-sm text-brand-400 hover:text-brand-300"
      >
        ← Back to matches
      </Link>

      <section className="card space-y-5">
        <div className="text-center">
          <p className="text-sm text-brand-400">
            {match.competition_name || "Football match"}
          </p>
          <p className="mt-1 text-xs text-slate-400">
            {match.country || ""} {match.season ? `· ${match.season}` : ""}
          </p>
          <p className="mt-2 text-sm text-slate-400">{date}</p>
        </div>

        <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-4 py-4">
          <div className="text-center">
            <h1 className="text-lg font-bold sm:text-2xl">
              {match.home_team}
            </h1>
            <p className="mt-1 text-xs text-slate-400">Home</p>
          </div>

          <div className="text-center">
            <p className="text-3xl font-bold tabular-nums sm:text-5xl">
              {match.home_score_ft ?? "-"} : {match.away_score_ft ?? "-"}
            </p>
            <p className="mt-2 text-xs uppercase tracking-wider text-green-400">
              {match.status || "Finished"}
            </p>
          </div>

          <div className="text-center">
            <h2 className="text-lg font-bold sm:text-2xl">
              {match.away_team}
            </h2>
            <p className="mt-1 text-xs text-slate-400">Away</p>
          </div>
        </div>

        {match.home_score_ht != null && match.away_score_ht != null && (
          <p className="text-center text-sm text-slate-400">
            Half-time: {match.home_score_ht} - {match.away_score_ht}
          </p>
        )}

        <div className="flex flex-wrap justify-center gap-2 text-xs">
          <span className="badge">Result: {match.result_ft || "N/A"}</span>
          <span className="badge">
            Referee: {match.referee || "Unavailable"}
          </span>
        </div>
      </section>

      <section className="card space-y-4">
        <h2 className="text-lg font-bold">Match Statistics</h2>

        <div className="grid grid-cols-[1fr_auto_1fr] gap-3 border-b border-white/10 pb-3 text-xs text-slate-400">
          <span>{match.home_team}</span>
          <span>Statistic</span>
          <span className="text-right">{match.away_team}</span>
        </div>

        {statistics.map(([label, home, away]) => (
          <div
            key={String(label)}
            className="grid grid-cols-[1fr_auto_1fr] items-center gap-3 text-sm"
          >
            <span className="font-semibold tabular-nums">
              {home ?? "—"}
            </span>
            <span className="text-center text-slate-400">{label}</span>
            <span className="text-right font-semibold tabular-nums">
              {away ?? "—"}
            </span>
          </div>
        ))}
      </section>

      <section className="card space-y-3">
        <h2 className="text-lg font-bold">AI Match Analysis</h2>

        {prediction ? (
          <pre className="overflow-x-auto whitespace-pre-wrap text-sm text-slate-300">
            {JSON.stringify(prediction, null, 2)}
          </pre>
        ) : (
          <p className="text-sm text-slate-400">
            No verified prediction is available for this match yet.
            Historical results and statistics are shown above.
          </p>
        )}
      </section>
    </div>
  );
}
