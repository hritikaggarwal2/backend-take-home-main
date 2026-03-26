from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, String, Text, Index, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.utils import generate_uuid

from enum import Enum

class Pokemon(Base):
    __tablename__ = "pokemon"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(128))
    type1: Mapped[str]
    generation: Mapped[int]
    capture_rate: Mapped[int]
    is_legendary: Mapped[bool] = mapped_column(default=False)
    is_mythical: Mapped[bool] = mapped_column(default=False)
    is_baby: Mapped[bool] = mapped_column(default=False)
    type2: Mapped[Optional[str]] = mapped_column(default=None)
    evolution_chain_id: Mapped[Optional[int]] = mapped_column(default=None)


class Trainer(Base):
    __tablename__ = "trainers"

    name: Mapped[str]
    email: Mapped[str]
    id: Mapped[str] = mapped_column(
        primary_key=True, init=False, default_factory=generate_uuid, insert_default=generate_uuid,
    )
    created_at: Mapped[datetime] = mapped_column(
        init=False, default_factory=datetime.utcnow, insert_default=datetime.utcnow,
    )


class Ranger(Base):
    __tablename__ = "rangers"

    name: Mapped[str]
    email: Mapped[str]
    specialization: Mapped[str]
    id: Mapped[str] = mapped_column(
        primary_key=True, init=False, default_factory=generate_uuid, insert_default=generate_uuid,
    )
    created_at: Mapped[datetime] = mapped_column(
        init=False, default_factory=datetime.utcnow, insert_default=datetime.utcnow,
    )


class CampaignStatus(str, Enum):
    draft = "draft"
    active = "active"
    completed = "completed"
    archived = "archived"


class Campaign(Base):
    __tablename__ = "campaigns"

    name: Mapped[str]
    description: Mapped[Optional[str]]
    region: Mapped[str]
    start_date: Mapped[datetime]
    end_date: Mapped[datetime]
    creator_id: Mapped[str] = mapped_column(ForeignKey("rangers.id"))
    status: Mapped[CampaignStatus] = mapped_column(SQLEnum(CampaignStatus), default=CampaignStatus.draft)
    id: Mapped[str] = mapped_column(
        primary_key=True, init=False, default_factory=generate_uuid, insert_default=generate_uuid,
    )
    created_at: Mapped[datetime] = mapped_column(
        init=False, default_factory=datetime.utcnow, insert_default=datetime.utcnow,
    )


class Sighting(Base):
    __tablename__ = "sightings"

    pokemon_id: Mapped[int] = mapped_column(ForeignKey("pokemon.id"))
    ranger_id: Mapped[str] = mapped_column(ForeignKey("rangers.id"))
    region: Mapped[str]
    route: Mapped[str]
    date: Mapped[datetime]
    weather: Mapped[str]
    time_of_day: Mapped[str]
    height: Mapped[float]
    weight: Mapped[float]
    campaign_id: Mapped[Optional[str]] = mapped_column(ForeignKey("campaigns.id"), default=None)
    is_shiny: Mapped[bool] = mapped_column(default=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, default=None)
    latitude: Mapped[Optional[float]] = mapped_column(default=None)
    longitude: Mapped[Optional[float]] = mapped_column(default=None)
    is_confirmed: Mapped[bool] = mapped_column(default=False)
    id: Mapped[str] = mapped_column(
        primary_key=True, init=False, default_factory=generate_uuid, insert_default=generate_uuid,
    )

    __table_args__ = (
        Index("idx_sightings_pokemon_id", "pokemon_id"),
        Index("idx_sightings_ranger_id", "ranger_id"),
        Index("idx_sightings_region", "region"),
        Index("idx_sightings_date", "date"),
        Index("idx_sightings_weather", "weather"),
        Index("idx_sightings_time_of_day", "time_of_day"),
        Index("idx_sightings_date_id", "date", "id"),
        Index("idx_sightings_campaign_id", "campaign_id")
    )


class SightingConfirmation(Base):
    __tablename__ = "sightingconfirmation"

    sighting_id: Mapped[str] = mapped_column(ForeignKey("sightings.id"), unique=True)
    confirmed_by: Mapped[str] = mapped_column(ForeignKey("rangers.id"))
    id: Mapped[str] = mapped_column(
        primary_key=True, init=False, default_factory=generate_uuid, insert_default=generate_uuid,
    )
    confirmed_at: Mapped[datetime] = mapped_column(
        init=False, default_factory=datetime.utcnow, insert_default=datetime.utcnow,
    )
