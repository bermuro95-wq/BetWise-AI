import uuid

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class ExternalTeamID(Base):
    __tablename__ = "external_team_ids"

    __table_args__ = (
        UniqueConstraint(
            "data_source_id",
            "external_id",
            name="uq_external_team_provider_id",
        ),
        UniqueConstraint(
            "data_source_id",
            "team_id",
            name="uq_external_team_provider_team",
        ),
        CheckConstraint(
            "LENGTH(TRIM(external_id)) > 0",
            name="valid_external_team_id",
        ),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    data_source_id = Column(
        UUID(as_uuid=True),
        ForeignKey("data_sources.id", ondelete="CASCADE"),
        nullable=False,
    )

    team_id = Column(
        UUID(as_uuid=True),
        ForeignKey("teams.id", ondelete="CASCADE"),
        nullable=False,
    )

    external_id = Column(String(64), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class ExternalCompetitionID(Base):
    __tablename__ = "external_competition_ids"

    __table_args__ = (
        UniqueConstraint(
            "data_source_id",
            "external_id",
            name="uq_external_competition_provider_id",
        ),
        UniqueConstraint(
            "data_source_id",
            "competition_id",
            name="uq_external_competition_provider_competition",
        ),
        CheckConstraint(
            "LENGTH(TRIM(external_id)) > 0",
            name="valid_external_competition_id",
        ),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    data_source_id = Column(
        UUID(as_uuid=True),
        ForeignKey("data_sources.id", ondelete="CASCADE"),
        nullable=False,
    )

    competition_id = Column(
        UUID(as_uuid=True),
        ForeignKey("competitions.id", ondelete="CASCADE"),
        nullable=False,
    )

    external_id = Column(String(64), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class ExternalMatchID(Base):
    __tablename__ = "external_match_ids"

    __table_args__ = (
        UniqueConstraint(
            "data_source_id",
            "external_id",
            name="uq_external_match_provider_id",
        ),
        UniqueConstraint(
            "data_source_id",
            "match_id",
            name="uq_external_match_provider_match",
        ),
        CheckConstraint(
            "LENGTH(TRIM(external_id)) > 0",
            name="valid_external_match_id",
        ),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    data_source_id = Column(
        UUID(as_uuid=True),
        ForeignKey("data_sources.id", ondelete="CASCADE"),
        nullable=False,
    )

    match_id = Column(
        UUID(as_uuid=True),
        ForeignKey("matches.id", ondelete="CASCADE"),
        nullable=False,
    )

    external_id = Column(String(64), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
