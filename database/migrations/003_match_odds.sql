-- BetWise AI - Migration 003
-- Store historical bookmaker odds for matches.

CREATE TABLE IF NOT EXISTS match_odds (
    match_id UUID PRIMARY KEY
        REFERENCES matches(id) ON DELETE CASCADE,

    source VARCHAR(50) NOT NULL DEFAULT 'football-data.co.uk',

    home_odds NUMERIC(8, 3),
    draw_odds NUMERIC(8, 3),
    away_odds NUMERIC(8, 3),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT valid_home_odds CHECK (home_odds IS NULL OR home_odds > 0),
    CONSTRAINT valid_draw_odds CHECK (draw_odds IS NULL OR draw_odds > 0),
    CONSTRAINT valid_away_odds CHECK (away_odds IS NULL OR away_odds > 0)
);

CREATE INDEX IF NOT EXISTS idx_match_odds_source
    ON match_odds(source);
