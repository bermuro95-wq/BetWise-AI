import Link from "next/link";

export function MatchCard({ match }: { match: any }) {
  const score =
    match.home_score_ft != null
      ? `${match.home_score_ft} – ${match.away_score_ft}`
      : "vs";

  return (
    <Link
      href={`/matches/${match.match_id}`}
      className="card hover:border-brand-600/40 transition block"
    >
      <div className="text-xs text-gray-500 mb-2 flex justify-between">
        <span>{match.competition_name}</span>
        <span>{match.match_date}</span>
      </div>
      <div className="font-medium truncate">{match.home_team}</div>
      <div className="text-brand-400 font-semibold my-1">{score}</div>
      <div className="font-medium truncate text-gray-300">{match.away_team}</div>
      {match.result_ft && (
        <span className="badge mt-2 bg-gray-800 text-gray-300">{match.result_ft}</span>
      )}
    </Link>
  );
}
