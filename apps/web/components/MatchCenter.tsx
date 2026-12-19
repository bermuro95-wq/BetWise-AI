
"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  fetchLiveMatches,
  fetchUpcomingMatches,
  fetchMatches,
} from "@/lib/api";

type Match = {
  match_id: string;
  competition_name: string;
  country?: string;
  match_date: string;
  kickoff_time?: string | null;
  home_team: string;
  away_team: string;
  home_score_current?: number | null;
  away_score_current?: number | null;
  home_score_ft?: number | null;
  away_score_ft?: number | null;
  status: string;
};

type MatchResponse = {
  total: number;
  items: Match[];
};

function formatKickoff(match: Match) {
  if (!match.kickoff_time) return "Kickoff time unavailable";

  const date = new Date(match.kickoff_time);

  if (Number.isNaN(date.getTime())) return "Kickoff time unavailable";

  return date.toLocaleString("en-GB", {
    timeZone: "Africa/Addis_Ababa",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  }) + " EAT";
}

function formatDate(value: string) {
  if (!value) return "Date unavailable";

  return new Date(`${value}T00:00:00Z`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

function MatchCard({ match }: { match: Match }) {
  const isLive = match.status === "live";
  const isFinished =
    match.status === "finished" ||
    match.status === "FT" ||
    match.status === "AET" ||
    match.status === "PEN";

  const homeScore = isLive
    ? match.home_score_current ?? match.home_score_ft
    : match.home_score_ft;

  const awayScore = isLive
    ? match.away_score_current ?? match.away_score_ft
    : match.away_score_ft;

  const hasScore = homeScore != null && awayScore != null;

  return (
    <Link
      href={`/matches/${match.match_id}`}
      className="block min-w-0 rounded-2xl border border-white/10 bg-slate-900/80 p-4 transition hover:border-blue-500/50 hover:bg-slate-900"
    >
      <div className="flex min-w-0 items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="break-words text-xs text-slate-400">
            {match.competition_name}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            {formatDate(match.match_date)}
          </p>
        </div>

        {isLive ? (
          <span className="flex shrink-0 items-center gap-1.5 rounded-full border border-red-500/30 bg-red-500/10 px-2.5 py-1 text-xs font-semibold text-red-300">
            <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-red-400" />
            LIVE
          </span>
        ) : (
          <span className="shrink-0 rounded-full bg-white/5 px-2.5 py-1 text-xs text-slate-400">
            {isFinished ? "Finished" : "Scheduled"}
          </span>
        )}
      </div>

      <div className="mt-5 grid grid-cols-[1fr_auto] items-center gap-x-3 gap-y-3">
        <p className="min-w-0 break-words text-sm font-semibold text-white">
          {match.home_team}
        </p>
        <p className="text-right text-lg font-bold tabular-nums text-white">
          {hasScore ? homeScore : "—"}
        </p>

        <p className="min-w-0 break-words text-sm font-semibold text-white">
          {match.away_team}
        </p>
        <p className="text-right text-lg font-bold tabular-nums text-white">
          {hasScore ? awayScore : "—"}
        </p>
      </div>

      <div className="mt-4 border-t border-white/10 pt-3 text-xs text-slate-400">
        {isLive
          ? "Live score"
          : isFinished
            ? "Full-time result"
            : formatKickoff(match)}
        <span className="float-right text-blue-400">View match →</span>
      </div>
    </Link>
  );
}

function MatchSection({
  title,
  subtitle,
  matches,
  empty,
}: {
  title: string;
  subtitle: string;
  matches: Match[];
  empty: string;
}) {
  return (
    <section className="space-y-4">
      <div>
        <h2 className="text-xl font-bold text-white">{title}</h2>
        <p className="mt-1 text-sm text-slate-400">{subtitle}</p>
      </div>

      {matches.length > 0 ? (
        <div className="grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {matches.map((match) => (
            <MatchCard key={match.match_id} match={match} />
          ))}
        </div>
      ) : (
        <div className="rounded-2xl border border-white/10 bg-slate-900/50 p-6 text-center text-sm text-slate-400">
          {empty}
        </div>
      )}
    </section>
  );
}

export default function MatchCenter() {
  const [live, setLive] = useState<Match[]>([]);
  const [upcoming, setUpcoming] = useState<Match[]>([]);
  const [recent, setRecent] = useState<Match[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");

  const refreshLiveAndUpcoming = useCallback(async () => {
    const [liveResult, upcomingResult] = await Promise.allSettled([
      fetchLiveMatches({ page: 1, page_size: 30 }),
      fetchUpcomingMatches({ page: 1, page_size: 30 }),
    ]);

    if (liveResult.status === "fulfilled") {
      setLive((liveResult.value as MatchResponse).items ?? []);
    }

    if (upcomingResult.status === "fulfilled") {
      setUpcoming((upcomingResult.value as MatchResponse).items ?? []);
    }

    if (
      liveResult.status === "rejected" &&
      upcomingResult.status === "rejected"
    ) {
      throw new Error("Unable to load live and upcoming fixtures.");
    }

    setLastUpdated(
      new Date().toLocaleTimeString("en-GB", {
        timeZone: "Africa/Addis_Ababa",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      }) + " EAT"
    );
  }, []);

  useEffect(() => {
    let active = true;

    async function initialLoad() {
      try {
        const [liveResult, upcomingResult, recentResult] =
          await Promise.allSettled([
            fetchLiveMatches({ page: 1, page_size: 30 }),
            fetchUpcomingMatches({ page: 1, page_size: 30 }),
            fetchMatches({ page: 1, page_size: 50 }),
          ]);

        if (!active) return;

        if (liveResult.status === "fulfilled") {
          setLive((liveResult.value as MatchResponse).items ?? []);
        }

        if (upcomingResult.status === "fulfilled") {
          setUpcoming((upcomingResult.value as MatchResponse).items ?? []);
        }

        if (recentResult.status === "fulfilled") {
          const items =
            (recentResult.value as MatchResponse).items ?? [];

          setRecent(
            items
              .filter((match) =>
                ["finished", "FT", "AET", "PEN"].includes(match.status)
              )
              .slice(0, 9)
          );
        }

        if (
          liveResult.status === "rejected" &&
          upcomingResult.status === "rejected" &&
          recentResult.status === "rejected"
        ) {
          setError("Unable to connect to the BetWise AI API.");
        }

        setLastUpdated(
          new Date().toLocaleTimeString("en-GB", {
            timeZone: "Africa/Addis_Ababa",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
          }) + " EAT"
        );
      } catch {
        if (active) setError("Unable to load match data.");
      } finally {
        if (active) setLoading(false);
      }
    }

    initialLoad();

    const interval = window.setInterval(() => {
      if (active) {
        refreshLiveAndUpcoming().catch(() => {
          if (active) setError("Live match refresh failed. Retrying shortly.");
        });
      }
    }, 30000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, [refreshLiveAndUpcoming]);

  return (
    <div className="w-full min-w-0 space-y-8 pb-10">
      <section className="relative overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br from-slate-900 via-slate-900 to-blue-950 p-5 sm:rounded-3xl sm:p-8">
        <div className="pointer-events-none absolute -right-16 -top-20 h-64 w-64 rounded-full bg-blue-500/10 blur-3xl" />

        <div className="relative">
          <p className="text-xs font-semibold uppercase tracking-widest text-blue-400">
            BetWise AI · Match center
          </p>
          <h1 className="mt-3 text-3xl font-black text-white sm:text-4xl">
            Live & upcoming football
          </h1>
          <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-300">
            Follow live scores, explore upcoming fixtures, and review completed
            matches across supported competitions.
          </p>

          <div className="mt-5 flex flex-wrap items-center gap-3 text-xs text-slate-400">
            <span className="flex items-center gap-2">
              <span className="h-2 w-2 animate-pulse rounded-full bg-red-400" />
              Live scores
            </span>
            <span>·</span>
            <span>Times shown in Ethiopia time (EAT)</span>
            <span>·</span>
            <span>Refresh every 30 seconds</span>
          </div>
        </div>
      </section>

      {error && (
        <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-200">
          {error}
        </div>
      )}

      {loading ? (
        <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-8 text-center text-sm text-slate-400">
          Loading match center…
        </div>
      ) : (
        <>
          <MatchSection
            title="Live matches"
            subtitle="Matches currently marked as live by the BetWise database."
            matches={live}
            empty="There are no live matches in the database right now."
          />

          <MatchSection
            title="Upcoming fixtures"
            subtitle="Scheduled matches, with kickoff times in Ethiopia time."
            matches={upcoming}
            empty="No upcoming fixtures are currently available."
          />

          <MatchSection
            title="Recent completed matches"
            subtitle="Latest completed results available in the database."
            matches={recent}
            empty="No completed matches are currently available."
          />
        </>
      )}

      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-white/10 pt-4 text-xs text-slate-500">
        <span>
          {lastUpdated ? `Last checked: ${lastUpdated}` : "Waiting for data"}
        </span>
        <span>Informational analytics only · No betting or gambling features.</span>
      </div>
    </div>
  );
}
