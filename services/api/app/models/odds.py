
import uuid

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class MatchOdds(Base):
    __tablename__ = "match_odds"

    match_id = Column(
        UUID(as_uuid=True),
        ForeignKey("matches.id", ondelete="CASCADE"),
        primary_key=True,
    )

    source = Column(
        String(50),
        nullable=False,
        server_default="football-data.co.uk",
    )

    home_odds = Column(Numeric(8, 3))
    draw_odds = Column(Numeric(8, 3))
    away_odds = Column(Numeric(8, 3))

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "home_odds IS NULL OR home_odds > 0",
            name="valid_home_odds",
        ),
        CheckConstraint(
            "draw_odds IS NULL OR draw_odds > 0",
            name="valid_draw_odds",
        ),
        CheckConstraint(
            "away_odds IS NULL OR away_odds > 0",
            name="valid_away_odds",
        ),
    )
