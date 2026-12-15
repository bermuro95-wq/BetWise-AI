-- BetWise AI - Migration 004
-- Map external provider IDs to canonical BetWise entities.
-- Historical football-data.co.uk IDs remain unchanged.

BEGIN;

-- ============================================================
-- EXTERNAL TEAM IDS
-- ============================================================

CREATE TABLE IF NOT EXISTS external_team_ids (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    data_source_id UUID NOT NULL
        REFERENCES data_sources(id) ON DELETE CASCADE,

    team_id UUID NOT NULL
        REFERENCES teams(id) ON DELETE CASCADE,

    external_id VARCHAR(64) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_external_team_provider_id
        UNIQUE (data_source_id, external_id),

    CONSTRAINT uq_external_team_provider_team
        UNIQUE (data_source_id, team_id),

    CONSTRAINT valid_external_team_id
        CHECK (LENGTH(TRIM(external_id)) > 0)
);

CREATE INDEX IF NOT EXISTS idx_external_team_ids_team
    ON external_team_ids(team_id);


-- ============================================================
-- EXTERNAL COMPETITION IDS
-- ============================================================

CREATE TABLE IF NOT EXISTS external_competition_ids (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    data_source_id UUID NOT NULL
        REFERENCES data_sources(id) ON DELETE CASCADE,

    competition_id UUID NOT NULL
        REFERENCES competitions(id) ON DELETE CASCADE,

    external_id VARCHAR(64) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_external_competition_provider_id
        UNIQUE (data_source_id, external_id),

    CONSTRAINT uq_external_competition_provider_competition
        UNIQUE (data_source_id, competition_id),

    CONSTRAINT valid_external_competition_id
        CHECK (LENGTH(TRIM(external_id)) > 0)
);

CREATE INDEX IF NOT EXISTS idx_external_competition_ids_competition
    ON external_competition_ids(competition_id);


-- ============================================================
-- EXTERNAL MATCH IDS
-- ============================================================

CREATE TABLE IF NOT EXISTS external_match_ids (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    data_source_id UUID NOT NULL
        REFERENCES data_sources(id) ON DELETE CASCADE,

    match_id UUID NOT NULL
        REFERENCES matches(id) ON DELETE CASCADE,

    external_id VARCHAR(64) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT uq_external_match_provider_id
        UNIQUE (data_source_id, external_id),

    CONSTRAINT uq_external_match_provider_match
        UNIQUE (data_source_id, match_id),

    CONSTRAINT valid_external_match_id
        CHECK (LENGTH(TRIM(external_id)) > 0)
);

CREATE INDEX IF NOT EXISTS idx_external_match_ids_match
    ON external_match_ids(match_id);


COMMIT;
