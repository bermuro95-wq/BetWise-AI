
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Country(Base):
    __tablename__ = "countries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(3), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    name_am = Column(String(100))
    name_om = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Language(Base):
    __tablename__ = "languages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(10), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    is_rtl = Column(Boolean, nullable=False, server_default="false")


class Competition(Base):
    __tablename__ = "competitions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id = Column(String(64))
    code = Column(String(20))
    name = Column(String(150), nullable=False)
    name_am = Column(String(150))
    name_om = Column(String(150))
    country_id = Column(UUID(as_uuid=True), ForeignKey("countries.id"))
    gender = Column(String(10), server_default="male")
    type = Column(String(30))
    is_active = Column(Boolean, nullable=False, server_default="true")
    data_source = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now())


class Season(Base):
    __tablename__ = "seasons"

    __table_args__ = (
        UniqueConstraint("competition_id", "name"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    competition_id = Column(
        UUID(as_uuid=True),
        ForeignKey("competitions.id"),
        nullable=False,
    )
    name = Column(String(20), nullable=False)
    start_date = Column(Date)
    end_date = Column(Date)
    is_current = Column(Boolean, nullable=False, server_default="false")


class Team(Base):
    __tablename__ = "teams"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id = Column(String(64))
    name = Column(String(150), nullable=False)
    short_name = Column(String(50))
    name_am = Column(String(150))
    name_om = Column(String(150))
    country_id = Column(UUID(as_uuid=True), ForeignKey("countries.id"))
    logo_url = Column(Text)
    founded_year = Column(Integer)
    venue_name = Column(String(150))
    data_source = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now())
