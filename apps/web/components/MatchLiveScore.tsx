
"use client";

import { useEffect, useState } from "react";
import { fetchMatch } from "@/lib/api";

type Props = {
  matchId: string;
  initialMatch: any;
};

export default function MatchLiveScore({
  matchId,
  initialMatch,
}: Props) {
  const [match, setMatch] = useState(initialMatch);

  useEffect(() => {
    let active = true;

    async function refresh() {
      try {
        const updated = await fetchMatch(matchId);
        if (active) setMatch(updated);
      } catch {
        // Keep the last successfully loaded score.
      }
    }

    const interval = window.setInterval(refresh, 30000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, [matchId]);

  const isLive = match.status === "live";

  const homeScore = isLive
    ? match.home_score_current ?? match.home_score_ft
    : match.home_score_ft ?? match.home_score_current;

  const awayScore = isLive
    ? match.away_score_current ?? match.away_score_ft
    : match.away_score_ft ?? match.away_score_current;

  return (
    <>
      <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-4 py-4">
        <div className="text-center">
          <h1 className="text-lg font-bold sm:text-2xl">
            {match.home_team}
          </h1>
          <p className="mt-1 text-xs text-slate-400">Home</p>
        </div>

        <div className="text-center">
          <p className="text-3xl font-bold tabular-nums sm:text-5xl">
            {homeScore ?? "-"} : {awayScore ?? "-"}
          </p>

          <p
            className={`mt-2 text-xs uppercase tracking-wider ${
              isLive ? "font-bold text-red-400" : "text-slate-400"
            }`}
          >
            {isLive ? "● LIVE" : match.status || "Status unavailable"}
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
    </>
  );
}
