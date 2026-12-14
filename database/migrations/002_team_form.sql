-- BetWise AI - Migration 002
-- Store historical team-form features for each match.

CREATE TABLE IF NOT EXISTS match_team_form (
    match_id UUID PRIMARY KEY
        REFERENCES matches(id) ON DELETE CASCADE,

    features JSONB NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_match_team_form_created
    ON match_team_form(created_at);
