# NOTES

## Initial Task: Fix the data ingestion script

The data ingestion script had several issues preventing it from running:

1. Broken imports: Used `from database import ...` / `from models import ...` instead of
   `from app.database import ...` / `from app.models import ...`. Fixed by adding `sys.path`
   adjustment and using the `app.*` package imports. The starter script was also missing datetime
   import.
2. Wrong JSON filename: Referenced `pokedex.json` but the actual file is `pokedex_entries.json`.
3. Mismatched fields in `Sighting` constructor:
   1. Passing `id` explicitly instead of relying on the auto-generated fields
   2. Passing `pokemon_name` instead of `pokemon_id` and `confirmed` instead of `is_confirmed`.
4. Mismatched fields in `Pokemon` constructor:
   1. `species_name` instead of `name`.
5. Mismatched fields in `Ranger` constructor:
   1. Passing `id` explicitly instead of relying on the auto-generated fields

## Feature 1: Sighting Filters & Pagination

Implemented the `GET /sightings` endpoint as described in the README with limit default set to 10.
Sorted the list by date (with id as tie breaker) to ensure consistent pagination. Added database
indexes on all filterable sighting columns for performance. Added the relevant testing to validate
the solution.

## Feature 2: Research Campaigns

TODO

## Feature 3: Peer Confirmation System

TODO

## Feature 4: Regional Research Summary

TODO

## Feature 5: Pokémon Rarity & Encounter Rate Analysis

TODO

## Feature 6: Ranger Leaderboard

TODO

## Feature 7: Trainer Pokédex (Catch Tracking)

TODO
