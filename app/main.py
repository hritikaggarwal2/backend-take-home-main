from fastapi import FastAPI, HTTPException, Header, Query, Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from typing import Optional, Any
from datetime import datetime

from app.database import engine, SessionLocal, Base
from app.models import Pokemon, Trainer, Ranger, Sighting, Campaign, SightingConfirmation
from app.schemas import (
    TrainerCreate,
    TrainerResponse,
    RangerCreate,
    RangerResponse,
    PokemonResponse,
    PokemonSearchResult,
    SightingCreate,
    SightingResponse,
    PaginationSightingResponse,
    UserLookupResponse,
    MessageResponse,
    CampaignCreate,
    CampaignTransitionRequest,
    CampaignUpdate,
    CampaignResponse,
    CampaignSummaryResponse,
    ConfirmationResponse,
    RegionalSummaryResponse,
    PokemonSightingCount,
    RangerSightingCount,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Endeavor PokéTracker", version="0.0.1")


# ---------- helpers ----------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


REGION_TO_GENERATION = {
    "kanto": 1,
    "johto": 2,
    "hoenn": 3,
    "sinnoh": 4,
}


# ---------- Trainers ----------

@app.post("/trainers")
def create_trainer(trainer: TrainerCreate, db: Session = Depends(get_db)) -> Trainer:
    new_trainer = Trainer(name=trainer.name, email=trainer.email)
    db.add(new_trainer)
    db.commit()
    db.refresh(new_trainer)
    return new_trainer


@app.get("/trainers/{trainer_id}", response_model=TrainerResponse)
def get_trainer(trainer_id: str, db: Session = Depends(get_db)):
    trainer = db.query(Trainer).filter(Trainer.id == trainer_id).first()
    if not trainer:
        raise HTTPException(status_code=404, detail="Trainer not found")
    return trainer


# ---------- Rangers ----------

@app.post("/rangers", response_model=RangerResponse)
def create_ranger(ranger: RangerCreate, db: Session = Depends(get_db)):
    new_ranger = Ranger(
        name=ranger.name,
        email=ranger.email,
        specialization=ranger.specialization,
    )
    db.add(new_ranger)
    db.commit()
    db.refresh(new_ranger)
    return new_ranger


@app.get("/rangers/{ranger_id}", response_model=RangerResponse)
def get_ranger(ranger_id: str, db: Session = Depends(get_db)):
    ranger = db.query(Ranger).filter(Ranger.id == ranger_id).first()
    if not ranger:
        raise HTTPException(status_code=404, detail="Ranger not found")
    return ranger


@app.get("/rangers/{ranger_id}/sightings", response_model=list[SightingResponse])
def get_ranger_sightings(ranger_id: str, db: Session = Depends(get_db)):
    ranger = db.query(Ranger).filter(Ranger.id == ranger_id).first()
    if not ranger:
        raise HTTPException(status_code=404, detail="Ranger not found")
    sightings = db.query(Sighting).filter(Sighting.ranger_id == ranger_id).all()
    result = []
    for s in sightings:
        pokemon = db.query(Pokemon).filter(Pokemon.id == s.pokemon_id).first()
        resp = SightingResponse.model_validate(s)
        resp.pokemon_name = pokemon.name if pokemon else None
        resp.ranger_name = ranger.name
        result.append(resp)
    return result


# ---------- User Lookup ----------

@app.get("/users/lookup", response_model=UserLookupResponse)
def lookup_user(name: str = Query(...), db: Session = Depends(get_db)):
    trainer = db.query(Trainer).filter(Trainer.name == name).first()
    if trainer:
        return UserLookupResponse(id=trainer.id, name=trainer.name, role="trainer")
    ranger = db.query(Ranger).filter(Ranger.name == name).first()
    if ranger:
        return UserLookupResponse(id=ranger.id, name=ranger.name, role="ranger")
    raise HTTPException(status_code=404, detail="User not found")


# ---------- Pokédex ----------

@app.get("/pokedex", response_model=list[PokemonResponse])
def list_pokemon(db: Session = Depends(get_db)):
    pokemon_list = db.query(Pokemon).all()
    return pokemon_list


@app.get("/pokedex/search", response_model=list[PokemonSearchResult])
def search_pokemon(name: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return db.query(Pokemon).filter(Pokemon.name.ilike(f"{name}%")).all()


@app.get("/pokedex/{pokemon_id_or_region}")
def get_pokemon(pokemon_id_or_region: str, db: Session = Depends(get_db)):
    # Check if it's a numeric ID
    try:
        pokemon_id = int(pokemon_id_or_region)
        pokemon = db.query(Pokemon).filter(Pokemon.id == pokemon_id).first()
        if not pokemon:
            raise HTTPException(status_code=404, detail="Pokémon not found")
        return PokemonResponse.model_validate(pokemon)
    except ValueError:
        pass

    # Check if it's a region name or generation number
    region_lower = pokemon_id_or_region.lower()
    generation = REGION_TO_GENERATION.get(region_lower)
    if generation is None:
        try:
            generation = int(pokemon_id_or_region)
        except ValueError:
            raise HTTPException(status_code=404, detail="Invalid Pokémon ID or region name")

    pokemon_list = db.query(Pokemon).filter(Pokemon.generation == generation).all()
    return [PokemonResponse.model_validate(p) for p in pokemon_list]


# ---------- Sightings ----------

@app.get("/sightings", response_model=PaginationSightingResponse)
def list_sightings(
    db: Session = Depends(get_db),
    pokemon_id: Optional[int] = Query(None),
    region: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    time_of_day: Optional[str] = Query(None),
    ranger_id: Optional[str] = Query(None),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    query = db.query(Sighting)

    if pokemon_id is not None:
        query = query.filter(Sighting.pokemon_id == pokemon_id)

    if region is not None:
        query = query.filter(Sighting.region == region)

    if weather is not None:
        query = query.filter(Sighting.weather == weather)

    if time_of_day is not None:
        query = query.filter(Sighting.time_of_day == time_of_day)

    if ranger_id is not None:
        query = query.filter(Sighting.ranger_id == ranger_id)

    if date_from is not None:
        query = query.filter(Sighting.date >= date_from)

    if date_to is not None:
        query = query.filter(Sighting.date <= date_to)

    total = query.count()
    results = []

    sightings = query.order_by(Sighting.date.desc(), Sighting.id.asc()).limit(limit).offset(offset).all()
    for sighting in sightings:
        resp = SightingResponse.model_validate(sighting)
        results.append(resp)

    return PaginationSightingResponse(total=total, results=results)

@app.post("/sightings", response_model=SightingResponse)
def create_sighting(
    sighting: SightingCreate,
    db: Session = Depends(get_db),
    x_user_id: Optional[str] = Header(None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-ID header is required")

    # Check that user is a ranger
    ranger = db.query(Ranger).filter(Ranger.id == x_user_id).first()
    if not ranger:
        raise HTTPException(status_code=403, detail="Only rangers can log sightings")

    # Check pokemon exists
    pokemon = db.query(Pokemon).filter(Pokemon.id == sighting.pokemon_id).first()
    if not pokemon:
        raise HTTPException(status_code=404, detail="Pokémon not found")

    # Validate campaign if provided
    if sighting.campaign_id:
        # Check that campaign exists
        campaign = db.query(Campaign).filter(Campaign.id == sighting.campaign_id).first()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")

        if campaign.status != "active":
            raise HTTPException(status_code=400, detail="Sightings can only be added to active campaigns")

    new_sighting = Sighting(
        pokemon_id=sighting.pokemon_id,
        ranger_id=x_user_id,
        campaign_id=sighting.campaign_id,
        region=sighting.region,
        route=sighting.route,
        date=sighting.date,
        weather=sighting.weather,
        time_of_day=sighting.time_of_day,
        height=sighting.height,
        weight=sighting.weight,
        is_shiny=sighting.is_shiny,
        notes=sighting.notes,
        latitude=sighting.latitude,
        longitude=sighting.longitude,
    )
    db.add(new_sighting)
    db.commit()
    db.refresh(new_sighting)

    resp = SightingResponse.model_validate(new_sighting)
    resp.pokemon_name = pokemon.name
    resp.ranger_name = ranger.name
    return resp


@app.get("/sightings/{sighting_id}", response_model=SightingResponse)
def get_sighting(sighting_id: str, db: Session = Depends(get_db)):
    sighting = db.query(Sighting).filter(Sighting.id == sighting_id).first()
    if not sighting:
        raise HTTPException(status_code=404, detail="Sighting not found")

    pokemon = db.query(Pokemon).filter(Pokemon.id == sighting.pokemon_id).first()
    ranger = db.query(Ranger).filter(Ranger.id == sighting.ranger_id).first()

    resp = SightingResponse.model_validate(sighting)
    resp.pokemon_name = pokemon.name if pokemon else None
    resp.ranger_name = ranger.name if ranger else None
    return resp


@app.delete("/sightings/{sighting_id}", response_model=MessageResponse)
def delete_sighting(
    sighting_id: str,
    db: Session = Depends(get_db),
    x_user_id: Optional[str] = Header(None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-ID header is required")

    sighting = db.query(Sighting).filter(Sighting.id == sighting_id).first()
    if not sighting:
        raise HTTPException(status_code=404, detail="Sighting not found")

    if sighting.ranger_id != x_user_id:
        raise HTTPException(status_code=403, detail="You can only delete your own sightings")

    # Block deletion if sighting belongs to a completed or archived campaign
    if sighting.campaign_id:
        # Check that campaign exists
        campaign = db.query(Campaign).filter(Campaign.id == sighting.campaign_id).first()
        if campaign and campaign.status in ("completed", "archived"):
            raise HTTPException(status_code=400, detail="Cannot delete sightings from a completed or archived campaign")

    db.delete(sighting)
    db.commit()
    return MessageResponse(detail="Sighting deleted")


# ---------- Campaigns ----------


@app.post("/campaigns", response_model=CampaignResponse)
def create_campaign(
    campaign: CampaignCreate,
    db: Session = Depends(get_db),
    x_user_id: Optional[str] = Header(None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-ID header is required")

    # Check that user is a ranger
    ranger = db.query(Ranger).filter(Ranger.id == x_user_id).first()
    if not ranger:
        raise HTTPException(status_code=403, detail="Only rangers can create campaigns")

    new_campaign = Campaign(
        name=campaign.name,
        description=campaign.description,
        region=campaign.region,
        start_date=campaign.start_date,
        end_date=campaign.end_date,
        creator_id=x_user_id,
    )

    db.add(new_campaign)
    db.commit()
    db.refresh(new_campaign)
    return new_campaign


@app.get("/campaigns/{campaign_id}", response_model=CampaignResponse)
def get_campaign(campaign_id: str, db: Session = Depends(get_db)):
    # Check that campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@app.patch("/campaigns/{campaign_id}", response_model=CampaignResponse)
def update_campaign(
    campaign_id: str,
    updates: CampaignUpdate,
    db: Session = Depends(get_db),
    x_user_id: Optional[str] = Header(None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-ID header is required")

    # Check that user is a ranger
    ranger = db.query(Ranger).filter(Ranger.id == x_user_id).first()
    if not ranger:
        raise HTTPException(status_code=403, detail="Only rangers can update campaigns")

    # Check that campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    if campaign.status in ("completed", "archived"):
        raise HTTPException(status_code=400, detail="Cannot update a completed or archived campaign")

    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(campaign, field, value)

    db.commit()
    db.refresh(campaign)
    return campaign

@app.post("/campaigns/{campaign_id}/transition", response_model=CampaignResponse)
def transition_campaign(
    campaign_id: str,
    body: CampaignTransitionRequest,
    db: Session = Depends(get_db),
    x_user_id: Optional[str] = Header(None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-ID header is required")

    # Check that user is a ranger
    ranger = db.query(Ranger).filter(Ranger.id == x_user_id).first()
    if not ranger:
        raise HTTPException(status_code=403, detail="Only rangers can transition campaigns")

    # Check that campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    VALID_TRANSITIONS = {
        "draft": "active",
        "active": "completed",
        "completed": "archived",
    }

    expected_next = VALID_TRANSITIONS.get(campaign.status)
    if expected_next is None or body.status != expected_next:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid transition: cannot go from '{campaign.status}' to '{body.status}'",
        )

    campaign.status = body.status
    db.commit()
    db.refresh(campaign)
    return campaign


@app.get("/campaigns/{campaign_id}/summary", response_model=CampaignSummaryResponse)
def get_campaign_summary(campaign_id: str, db: Session = Depends(get_db)):
    # Check that campaign exists
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    sightings = db.query(Sighting).filter(Sighting.campaign_id == campaign_id).all()

    unique_species = set()
    contributing_rangers = set()
    dates = []

    for s in sightings:
        unique_species.add(s.pokemon_id)
        contributing_rangers.add(s.ranger_id)
        dates.append(s.date)

    observation_date_range = None
    if dates:
        observation_date_range = {
            "earliest": min(dates),
            "latest": max(dates),
        }

    return CampaignSummaryResponse(
        campaign_id=campaign.id,
        campaign_name=campaign.name,
        status=campaign.status,
        total_sightings=len(sightings),
        unique_species=len(unique_species),
        contributing_rangers=list(contributing_rangers),
        observation_date_range=observation_date_range,
    )


# ---------- Sighting Confirmation ----------


@app.post("/sightings/{sighting_id}/confirm", response_model=ConfirmationResponse)
def confirm_sighting(
    sighting_id: str,
    db: Session = Depends(get_db),
    x_user_id: Optional[str] = Header(None),
):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-ID header is required")

    # Check that user is a ranger
    ranger = db.query(Ranger).filter(Ranger.id == x_user_id).first()
    if not ranger:
        raise HTTPException(status_code=403, detail="Only rangers can confirm sightings")

    # Check sighting exists
    sighting = db.query(Sighting).filter(Sighting.id == sighting_id).first()
    if not sighting:
        raise HTTPException(status_code=404, detail="Sighting not found")

    # Check current ranger different from the sighting's ranger_id
    if sighting.ranger_id == x_user_id:
        raise HTTPException(status_code=403, detail="You cannot confirm your own sighting")

    # Check if already confirmed
    existing = db.query(SightingConfirmation).filter(
        SightingConfirmation.sighting_id == sighting_id
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="This sighting has already been confirmed")

    confirmation = SightingConfirmation(
        sighting_id=sighting_id,
        confirmed_by=x_user_id,
    )
    db.add(confirmation)
    sighting.is_confirmed = True
    db.commit()
    db.refresh(confirmation)
    return confirmation


@app.get("/sightings/{sighting_id}/confirmation", response_model=ConfirmationResponse)
def get_sighting_confirmation(
    sighting_id: str,
    db: Session = Depends(get_db),
):
    # Check sighting exists
    sighting = db.query(Sighting).filter(Sighting.id == sighting_id).first()
    if not sighting:
        raise HTTPException(status_code=404, detail="Sighting not found")

    confirmation = db.query(SightingConfirmation).filter(
        SightingConfirmation.sighting_id == sighting_id
    ).first()
    if not confirmation:
        raise HTTPException(status_code=404, detail="Sighting has not been confirmed")

    return confirmation


# ---------- Regional Summary ----------


@app.get("/regions/{region_name}/summary", response_model=RegionalSummaryResponse)
def get_regional_summary(
    region_name: str,
    db: Session = Depends(get_db),
):
    base = db.query(Sighting).filter(Sighting.region == region_name)

    # Total number of sightings
    total = base.count()
    if total == 0:
        raise HTTPException(status_code=404, detail="No sightings found for this region")

    confirmed = base.filter(Sighting.is_confirmed == True).count()

    # Unique species
    unique_species = base.with_entities(func.count(func.distinct(Sighting.pokemon_id))).scalar()

    # Top 5 most-sighted pokemons
    top_pokemon_rows = (
        base.with_entities(Sighting.pokemon_id, Pokemon.name, func.count(Sighting.id).label("count"))
        .join(Pokemon, Sighting.pokemon_id == Pokemon.id)
        .group_by(Sighting.pokemon_id, Pokemon.name)
        .order_by(func.count(Sighting.id).desc())
        .limit(5)
        .all()
    )
    top_pokemon = [
        PokemonSightingCount(pokemon_id=row[0], pokemon_name=row[1], count=row[2])
        for row in top_pokemon_rows
    ]

    # Top 5 contributing rangers
    top_ranger_rows = (
        base.with_entities(Sighting.ranger_id, Ranger.name, func.count(Sighting.id).label("count"))
        .join(Ranger, Sighting.ranger_id == Ranger.id)
        .group_by(Sighting.ranger_id, Ranger.name)
        .order_by(func.count(Sighting.id).desc())
        .limit(5)
        .all()
    )
    top_rangers = [
        RangerSightingCount(ranger_id=row[0], ranger_name=row[1], count=row[2])
        for row in top_ranger_rows
    ]

    # Weather breakdown
    weather_rows = (
        base.with_entities(Sighting.weather, func.count(Sighting.id))
        .group_by(Sighting.weather)
        .all()
    )
    weather_breakdown = {row[0]: row[1] for row in weather_rows}

    # Time of day breakdown
    tod_rows = (
        base.with_entities(Sighting.time_of_day, func.count(Sighting.id))
        .group_by(Sighting.time_of_day)
        .all()
    )
    time_of_day_breakdown = {row[0]: row[1] for row in tod_rows}

    return RegionalSummaryResponse(
        region=region_name,
        total_sightings=total,
        confirmed_sightings=confirmed,
        unconfirmed_sightings=total - confirmed,
        unique_species=unique_species,
        top_pokemon=top_pokemon,
        top_rangers=top_rangers,
        weather_breakdown=weather_breakdown,
        time_of_day_breakdown=time_of_day_breakdown,
    )