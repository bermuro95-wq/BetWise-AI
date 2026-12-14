
-- BetWise AI — Initial PostgreSQL Schema
-- Version: 001
-- Date: 2026-12-14
-- Database: PostgreSQL
-- Purpose: Initial production-oriented database structure

-- ============================================================
-- EXTENSIONS
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ============================================================
-- CORE REFERENCE TABLES
-- ============================================================

CREATE TABLE countries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(3) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    name_am VARCHAR(100),
    name_om VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE languages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(10) UNIQUE NOT NULL,
    name VARCHAR(50) NOT NULL,
    is_rtl BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE competitions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_id VARCHAR(64),
    code VARCHAR(20),
    name VARCHAR(150) NOT NULL,
    name_am VARCHAR(150),
    name_om VARCHAR(150),
    country_id UUID REFERENCES countries(id),
    gender VARCHAR(10) DEFAULT 'male',
    type VARCHAR(30),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    data_source VARCHAR(50),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE seasons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    competition_id UUID NOT NULL REFERENCES competitions(id),
    name VARCHAR(20) NOT NULL,
    start_date DATE,
    end_date DATE,
    is_current BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (competition_id, name),
    CHECK (start_date IS NULL OR end_date IS NULL OR end_date >= start_date)
);

CREATE TABLE teams (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_id VARCHAR(64),
    name VARCHAR(150) NOT NULL,
    short_name VARCHAR(50),
    name_am VARCHAR(150),
    name_om VARCHAR(150),
    country_id UUID REFERENCES countries(id),
    logo_url TEXT,
    founded_year INT,
    venue_name VARCHAR(150),
    data_source VARCHAR(50),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (founded_year IS NULL OR founded_year BETWEEN 1800 AND 2100)
);

CREATE TABLE competition_teams (
    competition_id UUID NOT NULL REFERENCES competitions(id),
    team_id UUID NOT NULL REFERENCES teams(id),
    season_id UUID NOT NULL REFERENCES seasons(id),
    PRIMARY KEY (competition_id, team_id, season_id)
);

-- ============================================================
-- MATCHES
-- ============================================================

CREATE TABLE matches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_id VARCHAR(64),
    competition_id UUID REFERENCES competitions(id),
    season_id UUID REFERENCES seasons(id),
    match_date DATE NOT NULL,
    kickoff_at TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL DEFAULT 'scheduled',
    home_team_id UUID NOT NULL REFERENCES teams(id),
    away_team_id UUID NOT NULL REFERENCES teams(id),
    home_score_ft SMALLINT,
    away_score_ft SMALLINT,
    home_score_ht SMALLINT,
    away_score_ht SMALLINT,
    referee VARCHAR(100),
    venue VARCHAR(150),
    data_source VARCHAR(50),
    source_updated_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT valid_match_status
        CHECK (status IN ('scheduled', 'live', 'finished', 'postponed', 'cancelled')),

    CONSTRAINT different_match_teams
        CHECK (home_team_id <> away_team_id),

    CONSTRAINT valid_full_time_scores
        CHECK (
            (home_score_ft IS NULL AND away_score_ft IS NULL)
            OR
            (home_score_ft >= 0 AND away_score_ft >= 0)
        ),

    CONSTRAINT valid_half_time_scores
        CHECK (
            (home_score_ht IS NULL AND away_score_ht IS NULL)
            OR
            (home_score_ht >= 0 AND away_score_ht >= 0)
        )
);

CREATE INDEX idx_matches_date ON matches(match_date);
CREATE INDEX idx_matches_competition ON matches(competition_id);
CREATE INDEX idx_matches_home_team ON matches(home_team_id);
CREATE INDEX idx_matches_away_team ON matches(away_team_id);
CREATE INDEX idx_matches_status ON matches(status);

CREATE TABLE match_statistics (
    match_id UUID PRIMARY KEY REFERENCES matches(id) ON DELETE CASCADE,
    home_shots SMALLINT,
    away_shots SMALLINT,
    home_shots_on_target SMALLINT,
    away_shots_on_target SMALLINT,
    home_possession NUMERIC(5,2),
    away_possession NUMERIC(5,2),
    home_corners SMALLINT,
    away_corners SMALLINT,
    home_fouls SMALLINT,
    away_fouls SMALLINT,
    home_yellow_cards SMALLINT,
    away_yellow_cards SMALLINT,
    home_red_cards SMALLINT,
    away_red_cards SMALLINT,
    home_xg NUMERIC(6,3),
    away_xg NUMERIC(6,3),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CHECK (home_shots IS NULL OR home_shots >= 0),
    CHECK (away_shots IS NULL OR away_shots >= 0),
    CHECK (home_shots_on_target IS NULL OR home_shots_on_target >= 0),
    CHECK (away_shots_on_target IS NULL OR away_shots_on_target >= 0),
    CHECK (home_possession IS NULL OR home_possession BETWEEN 0 AND 100),
    CHECK (away_possession IS NULL OR away_possession BETWEEN 0 AND 100),
    CHECK (home_xg IS NULL OR home_xg >= 0),
    CHECK (away_xg IS NULL OR away_xg >= 0)
);

-- ============================================================
-- USERS & AUTHENTICATION
-- ============================================================

CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT
);

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(150),
    preferred_language VARCHAR(10) DEFAULT 'en',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    role_id UUID REFERENCES roles(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_login_at TIMESTAMPTZ
);

CREATE TABLE user_profiles (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    avatar_url TEXT,
    timezone VARCHAR(50) DEFAULT 'Africa/Addis_Ababa',
    notification_prefs JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE favorites (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    entity_type VARCHAR(20) NOT NULL,
    entity_id UUID NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT valid_favorite_type
        CHECK (entity_type IN ('team', 'competition', 'match')),

    UNIQUE (user_id, entity_type, entity_id)
);

-- ============================================================
-- AI / MACHINE LEARNING
-- ============================================================

CREATE TABLE model_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    version VARCHAR(30) NOT NULL,
    algorithm VARCHAR(50),
    description TEXT,
    trained_at TIMESTAMPTZ,
    training_data_range_start DATE,
    training_data_range_end DATE,
    metrics JSONB,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (name, version),

    CHECK (
        training_data_range_start IS NULL
        OR training_data_range_end IS NULL
        OR training_data_range_end >= training_data_range_start
    )
);

CREATE TABLE predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    match_id UUID NOT NULL REFERENCES matches(id),
    model_version_id UUID NOT NULL REFERENCES model_versions(id),
    predicted_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    data_as_of TIMESTAMPTZ NOT NULL,

    prob_home NUMERIC(6,5),
    prob_draw NUMERIC(6,5),
    prob_away NUMERIC(6,5),

    prob_over_15 NUMERIC(6,5),
    prob_over_25 NUMERIC(6,5),
    prob_over_35 NUMERIC(6,5),
    prob_btts NUMERIC(6,5),

    expected_home_goals NUMERIC(6,3),
    expected_away_goals NUMERIC(6,3),

    confidence_score NUMERIC(5,4),
    explanation JSONB,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    UNIQUE (match_id, model_version_id),

    CONSTRAINT valid_outcome_probabilities
        CHECK (
            (prob_home IS NULL OR prob_home BETWEEN 0 AND 1)
            AND (prob_draw IS NULL OR prob_draw BETWEEN 0 AND 1)
            AND (prob_away IS NULL OR prob_away BETWEEN 0 AND 1)
        ),

    CONSTRAINT valid_probability_sum
        CHECK (
            prob_home IS NULL OR prob_draw IS NULL OR prob_away IS NULL
            OR ABS(prob_home + prob_draw + prob_away - 1.0) <= 0.001
        ),

    CHECK (prob_over_15 IS NULL OR prob_over_15 BETWEEN 0 AND 1),
    CHECK (prob_over_25 IS NULL OR prob_over_25 BETWEEN 0 AND 1),
    CHECK (prob_over_35 IS NULL OR prob_over_35 BETWEEN 0 AND 1),
    CHECK (prob_btts IS NULL OR prob_btts BETWEEN 0 AND 1),
    CHECK (confidence_score IS NULL OR confidence_score BETWEEN 0 AND 1),
    CHECK (expected_home_goals IS NULL OR expected_home_goals >= 0),
    CHECK (expected_away_goals IS NULL OR expected_away_goals >= 0)
);

CREATE TABLE prediction_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    prediction_id UUID NOT NULL REFERENCES predictions(id),
    match_id UUID NOT NULL REFERENCES matches(id),
    actual_result VARCHAR(1),
    actual_home_goals SMALLINT,
    actual_away_goals SMALLINT,
    correct_1x2 BOOLEAN,
    brier_score NUMERIC(8,6),
    evaluated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CHECK (actual_result IS NULL OR actual_result IN ('H', 'D', 'A')),
    CHECK (actual_home_goals IS NULL OR actual_home_goals >= 0),
    CHECK (actual_away_goals IS NULL OR actual_away_goals >= 0),
    CHECK (brier_score IS NULL OR brier_score BETWEEN 0 AND 2)
);

-- ============================================================
-- DATA INGESTION TRACKING
-- ============================================================

CREATE TABLE data_sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    provider_type VARCHAR(50),
    base_url TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    config JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ingestion_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data_source_id UUID REFERENCES data_sources(id),
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL,
    records_fetched INT DEFAULT 0,
    records_inserted INT DEFAULT 0,
    records_updated INT DEFAULT 0,
    error_message TEXT,
    metadata JSONB,

    CHECK (status IN ('running', 'success', 'failed', 'partial')),
    CHECK (records_fetched IS NULL OR records_fetched >= 0),
    CHECK (records_inserted IS NULL OR records_inserted >= 0),
    CHECK (records_updated IS NULL OR records_updated >= 0),
    CHECK (finished_at IS NULL OR finished_at >= started_at)
);

-- ============================================================
-- AUDIT
-- ============================================================

CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_id UUID,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50),
    entity_id UUID,
    details JSONB,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_created ON audit_logs(created_at);

-- ============================================================
-- INITIAL ROLE DATA
-- ============================================================

INSERT INTO roles (name, description) VALUES
    ('user', 'Standard registered user'),
    ('admin', 'Full administrative access'),
    ('analyst', 'Read-only access to AI and data management views');
