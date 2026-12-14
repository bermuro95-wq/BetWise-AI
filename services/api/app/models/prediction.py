
import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    JSON,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import Base


class ModelVersion(Base):
    __tablename__ = "model_versions"

    __table_args__ = (
        UniqueConstraint("name", "version"),
        CheckConstraint(
            "training_data_range_start IS NULL OR "
            "training_data_range_end IS NULL OR "
            "training_data_range_end >= training_data_range_start"
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    version = Column(String(30), nullable=False)
    algorithm = Column(String(50))
    description = Column(Text)
    trained_at = Column(DateTime(timezone=True))
    training_data_range_start = Column(Date)
    training_data_range_end = Column(Date)
    metrics = Column(JSON)
    is_active = Column(Boolean, nullable=False, server_default="false")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Prediction(Base):
    __tablename__ = "predictions"

    __table_args__ = (
        UniqueConstraint("match_id", "model_version_id"),
        CheckConstraint(
            "(prob_home IS NULL OR prob_home BETWEEN 0 AND 1) AND "
            "(prob_draw IS NULL OR prob_draw BETWEEN 0 AND 1) AND "
            "(prob_away IS NULL OR prob_away BETWEEN 0 AND 1)",
            name="valid_outcome_probabilities",
        ),
        CheckConstraint(
            "prob_home IS NULL OR prob_draw IS NULL OR prob_away IS NULL "
            "OR ABS(prob_home + prob_draw + prob_away - 1.0) <= 0.001",
            name="valid_probability_sum",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)
    model_version_id = Column(
        UUID(as_uuid=True),
        ForeignKey("model_versions.id"),
        nullable=False,
    )
    predicted_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    data_as_of = Column(DateTime(timezone=True), nullable=False)

    prob_home = Column(Numeric(6, 5))
    prob_draw = Column(Numeric(6, 5))
    prob_away = Column(Numeric(6, 5))

    prob_over_15 = Column(Numeric(6, 5))
    prob_over_25 = Column(Numeric(6, 5))
    prob_over_35 = Column(Numeric(6, 5))
    prob_btts = Column(Numeric(6, 5))

    expected_home_goals = Column(Numeric(6, 3))
    expected_away_goals = Column(Numeric(6, 3))

    confidence_score = Column(Numeric(5, 4))
    explanation = Column(JSON)

    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PredictionResult(Base):
    __tablename__ = "prediction_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    prediction_id = Column(
        UUID(as_uuid=True),
        ForeignKey("predictions.id"),
        nullable=False,
    )
    match_id = Column(UUID(as_uuid=True), ForeignKey("matches.id"), nullable=False)

    actual_result = Column(String(1))
    actual_home_goals = Column(SmallInteger)
    actual_away_goals = Column(SmallInteger)
    correct_1x2 = Column(Boolean)
    brier_score = Column(Numeric(8, 6))

    evaluated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
