from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Literal, Optional


# --- Trainer ---

class TrainerCreate(BaseModel):
    name: str
    email: str


class TrainerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    created_at: datetime


# --- Ranger ---

class RangerCreate(BaseModel):
    name: str
    email: str
    specialization: str


class RangerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    specialization: str
    created_at: datetime


# --- User Lookup ---

class UserLookupResponse(BaseModel):
    id: str
    name: str
    role: Literal["trainer", "ranger"]


# --- Pokemon ---

class PokemonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type1: str
    type2: Optional[str]
    generation: int
    is_legendary: bool
    is_mythical: bool
    is_baby: bool
    capture_rate: int
    evolution_chain_id: Optional[int]


class PokemonSearchResult(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type1: str
    type2: Optional[str]
    generation: int

# --- Campaigns ---

class CampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    region: str
    start_date: datetime
    end_date: datetime


class CampaignTransitionRequest(BaseModel):
    status: Literal["active", "completed", "archived"]


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    region: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class CampaignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: Optional[str]
    region: str
    start_date: datetime
    end_date: datetime
    status: str
    creator_id: str
    created_at: datetime


class CampaignSummaryResponse(BaseModel):
    campaign_id: str
    campaign_name: str
    status: str
    total_sightings: int
    unique_species: int
    contributing_rangers: list[str]
    observation_date_range: Optional[dict] = None

# --- Sighting ---

class SightingCreate(BaseModel):
    pokemon_id: int
    region: str
    route: str
    date: datetime
    weather: Literal["sunny", "rainy", "snowy", "sandstorm", "foggy", "clear"]
    time_of_day: Literal["morning", "day", "night"]
    height: float
    weight: float
    is_shiny: bool = False
    notes: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    campaign_id: Optional[str] = None


class SightingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    pokemon_id: int
    ranger_id: str
    campaign_id: Optional[str] = None
    region: str
    route: str
    date: datetime
    weather: str
    time_of_day: str
    height: float
    weight: float
    is_shiny: bool
    notes: Optional[str]
    is_confirmed: bool
    pokemon_name: Optional[str] = None
    ranger_name: Optional[str] = None

class PaginationSightingResponse(BaseModel):
    total: int
    results: list[SightingResponse]

# --- Sighting Confirmation ---

class ConfirmationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    sighting_id: str
    confirmed_by: str
    confirmed_at: datetime

# --- Regional Summary ---

class PokemonSightingCount(BaseModel):
    pokemon_id: int
    pokemon_name: str
    count: int


class RangerSightingCount(BaseModel):
    ranger_id: str
    ranger_name: str
    count: int


class RegionalSummaryResponse(BaseModel):
    region: str
    total_sightings: int
    confirmed_sightings: int
    unconfirmed_sightings: int
    unique_species: int
    top_pokemon: list[PokemonSightingCount]
    top_rangers: list[RangerSightingCount]
    weather_breakdown: dict[str, int]
    time_of_day_breakdown: dict[str, int]

# --- Generic ---

class MessageResponse(BaseModel):
    detail: str
