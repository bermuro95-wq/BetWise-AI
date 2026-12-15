
import Link from "next/link";

export function MatchCard({ match }: { match: any }) {
  const score =
    match.home_score_ft != null
      ? `${match.home_score_ft} – ${match.away_score_ft}`
      : "vs";

  return (
    <Link
      href={`/matches/${match.match_id}`}
      className="card block min-w-0 overflow-hidden transition hover:border-brand-600/40"
    >
      <div className="mb-3 flex min-w-0 flex-wrap items-start justify-between gap-x-2 gap-y-1 text-xs text-gray-500">
        <span className="min-w-0 break-words">
          {match.competition_name}
        </span>
        <span className="shrink-0">{match.match_date}</span>
      </div>

      <div className="break-words font-medium">
        {match.home_team}
      </div>

      <div className="my-2 text-lg font-semibold text-brand-400">
        {score}
      </div>

      <div className="break-words font-medium text-gray-300">
        {match.away_team}
      </div>

      {match.result_ft && (
        <span className="badge mt-3 bg-gray-800 text-gray-300">
          {match.result_ft}
        </span>
      )}
    </Link>
  );
}
