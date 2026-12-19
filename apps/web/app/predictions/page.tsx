
import Link from "next/link";
import {
  fetchUpcomingMatches,
  fetchPrediction,
} from "@/lib/api";

export const dynamic = "force-dynamic";

function percentage(value: unknown) {
  if (value === null || value === undefined) return "—";
  const n = Number(value);
  return Number.isFinite(n) ? `${(n * 100).toFixed(1)}%` : "—";
}

function kickoffLabel(value: string | null | undefined) {
  if (!value) return "Kickoff time unavailable";

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Kickoff time unavailable";

  return date.toLocaleString("en-GB", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Africa/Addis_Ababa",
  }) + " EAT";
}

export default async function PredictionsPage() {
  let matches: any[] = [];
  let loadingError = false;

  try {
    const data = await fetchUpcomingMatches({
      page: 1,
      page_size: 30,
    });

    const upcoming = data.items || [];

    matches = await Promise.all(
      upcoming.map(async (match: any) => {
        try {
          const prediction = await fetchPrediction(match.match_id);
          return { ...match, prediction };
        } catch {
          return { ...match, prediction: null };
        }
      })
    );
  } catch {
    loadingError = true;
  }

  const predictedCount = matches.filter((m) => m.prediction).length;

  return (
    <div className="min-w-0 space-y-6">
      <header>
        <h1 className="text-xl font-bold sm:text-2xl">
          AI Prediction Center
        </h1>
        <p className="mt-2 text-sm leading-6 text-gray-400">
          Upcoming fixtures and saved predictions from the trained
          BetWise AI machine-learning models.
        </p>
      </header>

      <section className="card space-y-3 border-blue-500/20">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-semibold text-white">
            Current model: betwise-ml-v1
          </h2>
          <span className="rounded-full border border-blue-400/20 bg-blue-400/10 px-3 py-1 text-xs text-blue-300">
            Experimental ML
          </span>
        </div>

        <p className="text-sm leading-6 text-gray-400">
          Uses trained models for match outcome probabilities,
          over/under 2.5 goals, both teams to score, and expected goals.
          Predictions are saved before kickoff and are not live in-play forecasts.
        </p>

        <div className="flex flex-wrap gap-4 text-xs text-gray-400">
          <span>Upcoming fixtures: {matches.length}</span>
          <span>Saved predictions: {predictedCount}</span>
        </div>

        <p className="text-xs leading-5 text-amber-200/80">
          Model evaluation is limited. Estimates are informational
          and are not guaranteed outcomes.
        </p>
      </section>

      {loadingError && (
        <div className="rounded-xl border border-amber-700/40 bg-amber-950/20 p-4 text-sm text-amber-200">
          Unable to load upcoming fixtures. Check the API connection.
        </div>
      )}

      <section>
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-white">
              Upcoming fixtures
            </h2>
            <p className="mt-1 text-xs text-gray-500">
              Kickoff times are shown in Ethiopia time (EAT).
            </p>
          </div>

          <Link
            href="/matches"
            className="text-sm font-medium text-blue-400 hover:text-blue-300"
          >
            Match center →
          </Link>
        </div>

        <div className="grid min-w-0 grid-cols-1 gap-3 lg:grid-cols-2">
          {matches.map((match) => {
            const p = match.prediction;

            return (
              <article
                key={match.match_id}
                className="card min-w-0 space-y-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-gray-500">
                  <span>{match.competition_name || "Football"}</span>
                  <span>{kickoffLabel(match.kickoff_time)}</span>
                </div>

                <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-2 text-center">
                  <span className="break-words text-sm font-semibold text-white sm:text-base">
                    {match.home_team}
                  </span>
                  <span className="text-xs text-gray-500">VS</span>
                  <span className="break-words text-sm font-semibold text-white sm:text-base">
                    {match.away_team}
                  </span>
                </div>

                {p ? (
                  <div className="space-y-3 border-t border-white/10 pt-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs text-emerald-300">
                        Saved AI prediction
                      </span>
                      <span className="text-xs text-gray-500">
                        {p.model_version}
                      </span>
                    </div>

                    <div className="grid grid-cols-3 gap-2 text-center">
                      <div className="rounded-lg bg-white/5 p-2">
                        <p className="text-xs text-gray-400">Home</p>
                        <p className="mt-1 font-bold text-blue-300">
                          {percentage(p.prob_home)}
                        </p>
                      </div>
                      <div className="rounded-lg bg-white/5 p-2">
                        <p className="text-xs text-gray-400">Draw</p>
                        <p className="mt-1 font-bold text-amber-300">
                          {percentage(p.prob_draw)}
                        </p>
                      </div>
                      <div className="rounded-lg bg-white/5 p-2">
                        <p className="text-xs text-gray-400">Away</p>
                        <p className="mt-1 font-bold text-emerald-300">
                          {percentage(p.prob_away)}
                        </p>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-2 text-xs">
                      <div className="rounded-lg bg-white/5 p-2">
                        <span className="text-gray-400">Over 2.5</span>
                        <strong className="ml-2 text-white">
                          {percentage(p.prob_over_25)}
                        </strong>
                      </div>
                      <div className="rounded-lg bg-white/5 p-2">
                        <span className="text-gray-400">BTTS yes</span>
                        <strong className="ml-2 text-white">
                          {percentage(p.prob_btts_yes)}
                        </strong>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="rounded-lg border border-white/10 bg-white/[0.03] p-3 text-xs text-gray-400">
                    No saved prediction for this fixture yet.
                    The prediction generator must run before kickoff.
                  </div>
                )}

                <Link
                  href={`/matches/${match.match_id}`}
                  className="block rounded-lg border border-blue-500/30 px-4 py-2.5 text-center text-sm font-semibold text-blue-300 transition hover:bg-blue-500/10"
                >
                  View match analysis →
                </Link>
              </article>
            );
          })}

          {!loadingError && matches.length === 0 && (
            <div className="col-span-full rounded-xl border border-white/10 p-6 text-center">
              <p className="font-medium text-gray-300">
                No upcoming fixtures found.
              </p>
              <p className="mt-2 text-sm text-gray-500">
                Check fixture ingestion and the upcoming match database.
              </p>
            </div>
          )}
        </div>
      </section>

      <p className="text-xs leading-5 text-gray-500">
        Informational analytics only · No betting or gambling features.
      </p>
    </div>
  );
}
