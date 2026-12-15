
import Link from "next/link";
import { fetchMatch, fetchPrediction } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function MatchDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  let match: any = null;
  let prediction: any = null;
  let error: string | null = null;

  try {
    match = await fetchMatch(id);

    try {
      prediction = await fetchPrediction(id);
    } catch {
      prediction = null;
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
          &larr; Back to matches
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

  const probabilities = prediction
    ? [
        {
          label: match.home_team,
          value: Number(prediction.prob_home ?? 0),
          color: "bg-blue-500",
          textColor: "text-blue-400",
        },
        {
          label: "Draw",
          value: Number(prediction.prob_draw ?? 0),
          color: "bg-amber-500",
          textColor: "text-amber-400",
        },
        {
          label: match.away_team,
          value: Number(prediction.prob_away ?? 0),
          color: "bg-emerald-500",
          textColor: "text-emerald-400",
        },
      ]
    : [];

  const supportingStats = prediction
    ? [
        {
          label: "Home points (last 5)",
          value: prediction.supporting_stats?.home_points_last_5,
        },
        {
          label: "Away points (last 5)",
          value: prediction.supporting_stats?.away_points_last_5,
        },
        {
          label: "Home points (last 10)",
          value: prediction.supporting_stats?.home_points_last_10,
        },
        {
          label: "Away points (last 10)",
          value: prediction.supporting_stats?.away_points_last_10,
        },
        {
          label: "H2H meetings",
          value: prediction.supporting_stats?.h2h_meetings,
        },
        {
          label: "H2H home wins",
          value: prediction.supporting_stats?.h2h_home_wins,
        },
        {
          label: "H2H draws",
          value: prediction.supporting_stats?.h2h_draws,
        },
        {
          label: "H2H away wins",
          value: prediction.supporting_stats?.h2h_away_wins,
        },
      ]
    : [];

  return (
    <div className="space-y-6">
      <Link
        href="/matches"
        className="text-sm text-brand-400 hover:text-brand-300"
      >
        &larr; Back to matches
      </Link>

      {/* Match information */}
      <section className="card space-y-5">
        <div className="text-center">
          <p className="text-sm text-brand-400">
            {match.competition_name || "Football match"}
          </p>

          <p className="mt-1 text-xs text-slate-400">
            {match.country || ""}
            {match.season ? ` - ${match.season}` : ""}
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

        {match.home_score_ht != null &&
          match.away_score_ht != null && (
            <p className="text-center text-sm text-slate-400">
              Half-time: {match.home_score_ht} - {match.away_score_ht}
            </p>
          )}

        <div className="flex flex-wrap justify-center gap-2 text-xs">
          <span className="badge">
            Result: {match.result_ft || "N/A"}
          </span>

          <span className="badge">
            Referee: {match.referee || "Unavailable"}
          </span>
        </div>
      </section>

      {/* Match statistics */}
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
              {home ?? "N/A"}
            </span>

            <span className="text-center text-slate-400">
              {label}
            </span>

            <span className="text-right font-semibold tabular-nums">
              {away ?? "N/A"}
            </span>
          </div>
        ))}
      </section>

      {/* AI Match Analysis */}
      <section className="card space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold">AI Match Analysis</h2>
            <p className="mt-1 text-xs text-slate-400">
              Statistical match outcome analysis
            </p>
          </div>

          <span className="rounded-full border border-amber-500/30 bg-amber-500/10 px-3 py-1 text-xs font-medium text-amber-300">
            Experimental Model
          </span>
        </div>

        {prediction ? (
          <>
            {/* Outcome probabilities */}
            <div className="space-y-4">
              <h3 className="text-sm font-semibold text-slate-300">
                Match Outcome Probabilities
              </h3>

              {probabilities.map((item) => {
                const percentage = Math.max(
                  0,
                  Math.min(100, item.value * 100)
                );

                return (
                  <div key={item.label} className="space-y-2">
                    <div className="flex items-center justify-between gap-3 text-sm">
                      <span className="font-medium">
                        {item.label}
                      </span>

                      <span className={`font-bold tabular-nums ${item.textColor}`}>
                        {percentage.toFixed(2)}%
                      </span>
                    </div>

                    <div className="h-2.5 overflow-hidden rounded-full bg-white/10">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${item.color}`}
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Expected goals */}
            <div className="space-y-3">
              <h3 className="text-sm font-semibold text-slate-300">
                Expected Goals (xG)
              </h3>

              <div className="grid grid-cols-2 gap-3">
                <div className="rounded-xl border border-white/10 bg-white/5 p-4 text-center">
                  <p className="text-3xl font-bold tabular-nums text-blue-400">
                    {Number(
                      prediction.expected_home_goals ?? 0
                    ).toFixed(2)}
                  </p>

                  <p className="mt-2 text-xs text-slate-400">
                    {match.home_team}
                  </p>
                </div>

                <div className="rounded-xl border border-white/10 bg-white/5 p-4 text-center">
                  <p className="text-3xl font-bold tabular-nums text-emerald-400">
                    {Number(
                      prediction.expected_away_goals ?? 0
                    ).toFixed(2)}
                  </p>

                  <p className="mt-2 text-xs text-slate-400">
                    {match.away_team}
                  </p>
                </div>
              </div>
            </div>

            {/* Supporting statistics */}
            <div className="space-y-3">
              <h3 className="text-sm font-semibold text-slate-300">
                Supporting Statistics
              </h3>

              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                {supportingStats.map((item) => (
                  <div
                    key={item.label}
                    className="rounded-lg border border-white/10 bg-white/5 p-3"
                  >
                    <p className="text-xs leading-5 text-slate-400">
                      {item.label}
                    </p>

                    <p className="mt-1 text-xl font-bold tabular-nums">
                      {item.value ?? "N/A"}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            {/* Model transparency */}
            <div className="space-y-3 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">
              <h3 className="text-sm font-semibold text-amber-300">
                Model Transparency
              </h3>

              <p className="text-sm leading-6 text-slate-300">
                {prediction.model_description ||
                  "Experimental statistical model."}
              </p>

              <p className="text-xs leading-5 text-slate-400">
                {prediction.confidence_note ||
                  "This prediction has not been independently validated."}
              </p>

              <div className="grid grid-cols-2 gap-3 border-t border-white/10 pt-3 text-xs text-slate-400">
                <div>
                  <p>Model version</p>
                  <p className="mt-1 font-semibold text-slate-200">
                    {prediction.model_version || "Unavailable"}
                  </p>
                </div>

                <div>
                  <p>Data as of</p>
                  <p className="mt-1 font-semibold text-slate-200">
                    {prediction.data_as_of || "Unavailable"}
                  </p>
                </div>
              </div>
            </div>
          </>
        ) : (
          <div className="rounded-xl border border-white/10 bg-white/5 p-4">
            <p className="text-sm text-slate-400">
              No prediction is available for this match yet.
              Historical results and statistics are shown above.
            </p>
          </div>
        )}

        <p className="border-t border-white/10 pt-3 text-xs leading-5 text-slate-500">
          BetWise AI · Informational analytics only · No betting or gambling features.
        </p>
      </section>
    </div>
  );
}
