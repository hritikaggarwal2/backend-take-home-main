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

Added the `Campaign` model and implemented full CRUD, transition, and summary endpoint as described
in README. Along with this, now sightings can now be optionally linked with an active campaign via
`campaign_id`. Added the relevant testing to validate the solution.

## Notes before next steps:

At this point, I reconsidered the implementation plan for the remaining feature work based on the
remaining time at hand. Given the extensive scope of the remaining features, I will focus on
implementing only Feature 3 and Feature 4. From a quick glance, Feature 3 seems like a foundational
piece for the other features and Feature 4 appears to be an important high-value endpoint that will
directly improve the overall performance concerns.

## Feature 3: Peer Confirmation System

Implemented the peer confirmation system for sightings as described in the README. Added proper
error handling with appropriate HTTP status codes for all edge cases and implemented the relevant
testing to validate the solution.

## Feature 4: Regional Research Summary

Implemented regional summary endpoint as per the README. All aggregations are performed via SQL
queries rather than loading all sighting rows into Python. This keeps the endpoint performant even
for regions with 10,000+ sightings, since the database handles the aggregation and only returns
small result sets. The existing index on `sightings` ensures the filter is performant as requested
by the task.

## Feature 5: Pokémon Rarity & Encounter Rate Analysis

TODO : Skipping for now due to time constraints.

## Feature 6: Ranger Leaderboard

TODO : Skipping for now due to time constraints.

## Feature 7: Trainer Pokédex (Catch Tracking)

TODO : Skipping for now due to time constraints.
