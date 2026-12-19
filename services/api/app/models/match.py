import uuid

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.db.base import Base


class CompetitionTeam(Base):
    __tablename__ = "competition_teams"

    competition_id = Column(
        UUID(as_uuid=True),
        ForeignKey("competitions.id"),
        primary_key=True,
    )

    team_id = Column(
        UUID(as_uuid=True),
        ForeignKey("teams.id"),
        primary_key=True,
    )

    season_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seasons.id"),
        primary_key=True,
    )


class Match(Base):
    __tablename__ = "matches"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id = Column(String(64))

    competition_id = Column(
        UUID(as_uuid=True),
        ForeignKey("competitions.id"),
    )

    season_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seasons.id"),
    )

    match_date = Column(Date, nullable=False)
    kickoff_at = Column(DateTime(timezone=True))

    status = Column(
        String(20),
        nullable=False,
        server_default="scheduled",
    )

    home_team_id = Column(
        UUID(as_uuid=True),
        ForeignKey("teams.id"),
        nullable=False,
    )

    away_team_id = Column(
        UUID(as_uuid=True),
        ForeignKey("teams.id"),
        nullable=False,
    )

    # Current score while the match is in progress.
    home_score_current = Column(SmallInteger)
    away_score_current = Column(SmallInteger)

    # Official final score.
    home_score_ft = Column(SmallInteger)
    away_score_ft = Column(SmallInteger)

    # Half-time score.
    home_score_ht = Column(SmallInteger)
    away_score_ht = Column(SmallInteger)

    referee = Column(String(100))
    venue = Column(String(150))

    data_source = Column(String(50))
    source_updated_at = Column(DateTime(timezone=True))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('scheduled', 'live', 'finished', 'postponed', 'cancelled')",
            name="valid_match_status",
        ),
        CheckConstraint(
            "home_team_id <> away_team_id",
            name="different_match_teams",
        ),
        CheckConstraint(
            """
            (home_score_current IS NULL AND away_score_current IS NULL)
            OR
            (home_score_current >= 0 AND away_score_current >= 0)
            """,
            name="valid_current_scores",
        ),
    )


class MatchStatistic(Base):
    __tablename__ = "match_statistics"

    match_id = Column(
        UUID(as_uuid=True),
        ForeignKey("matches.id", ondelete="CASCADE"),
        primary_key=True,
    )

    home_shots = Column(SmallInteger)
    away_shots = Column(SmallInteger)

    home_shots_on_target = Column(SmallInteger)
    away_shots_on_target = Column(SmallInteger)

    home_possession = Column(Numeric(5, 2))
    away_possession = Column(Numeric(5, 2))

    home_corners = Column(SmallInteger)
    away_corners = Column(SmallInteger)

    home_fouls = Column(SmallInteger)
    away_fouls = Column(SmallInteger)

    home_yellow_cards = Column(SmallInteger)
    away_yellow_cards = Column(SmallInteger)

    home_red_cards = Column(SmallInteger)
    away_red_cards = Column(SmallInteger)

    home_xg = Column(Numeric(6, 3))
    away_xg = Column(Numeric(6, 3))

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class MatchTeamForm(Base):
    """
    Historical team-form features associated with a match.
    """

    __tablename__ = "match_team_form"

    match_id = Column(
        UUID(as_uuid=True),
        ForeignKey("matches.id", ondelete="CASCADE"),
        primary_key=True,
    )

    features = Column(JSONB, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )