-- BetWise AI: separate live scores from full-time scores.
-- Historical full-time results remain unchanged.

ALTER TABLE matches
    ADD COLUMN IF NOT EXISTS home_score_current SMALLINT,
    ADD COLUMN IF NOT EXISTS away_score_current SMALLINT;

ALTER TABLE matches
    ADD CONSTRAINT valid_current_scores
    CHECK (
        (home_score_current IS NULL AND away_score_current IS NULL)
        OR
        (home_score_current >= 0 AND away_score_current >= 0)
    );