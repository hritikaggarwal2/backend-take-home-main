# NOTES

## Prioritization

Implemented Features 0 to 4 with depth (clean code, tests, performance) over breadth.

- **Features 0 – 4 chosen because**:
  - Seed file fix is prerequisite
  - Filters/pagination helps slowly onboard to the codebase with a simpler task.
  - Campaigns adds the richest domain modeling
  - Confirmation is foundational for downstream analytics
  - Regional summary is high-value reporting endpoint while simultaneously addressing a known perf
    bottleneck.
- **Features 5 – 7 deferred**:
  - Rarity Analysis needs careful anomaly-detection design (not worth rushing)
  - Leaderboard and Catch Tracking are lower-priority and isolated — no other features depend on
    them.

---

## Initial Task: Fix the Seed Script

Fixed `scripts/seed.py`:

- corrected imports to `app.*` with `sys.path` fix
- renamed `pokedex.json` -> `pokedex_entries.json`
- fixed mismatched constructor fields (`species_name` -> `name`, `pokemon_name` -> `pokemon_id`,
  `confirmed` -> `is_confirmed`)
- removed explicit `id` args for auto-generated UUID fields
- added missing `datetime` import.

---

## Feature 1: Sighting Filters & Pagination

Implemented `GET /sightings` with filters (`pokemon_id`, `region`, `weather`, `time_of_day`,
`ranger_id`, `date_from`/`date_to`), `limit`/`offset` pagination (default 10), and `total` count in
response. Ordered by `date DESC, id ASC` for deterministic paging. Added indexes on all filterable
columns plus a composite `(date, id)` index.

---

## Feature 2: Research Campaigns

New `Campaign` model with lifecycle state machine (`draft -> active -> completed -> archived`).
Sightings optionally link to a campaign via `campaign_id`. Only active campaigns accept new
sightings, while completed/archived campaigns lock their sightings (no edits/deletes). Transitions
validated via `VALID_TRANSITIONS` dict — invalid moves return 400. Full CRUD + transition + summary
endpoints.

---

## Feature 3: Peer Confirmation

New `SightingConfirmation` model with unique constraint on `sighting_id` (one confirmation per
sighting, enforced at DB level). Denormalized `is_confirmed` boolean on `Sighting` for fast reads -
updated atomically with the confirmation insert. Guards: must be a ranger, cannot confirm own
sighting, 409 if already confirmed.

---

## Feature 4: Regional Research Summary

`GET /regions/{region_name}/summary` — all aggregations done in SQL (`COUNT`, `GROUP BY`, `JOIN`) so
the DB returns small result sets regardless of region size. This directly addresses the reported
perf issue with 10k+ sighting regions. The index on `sightings.region` accelerates the base filter.

---

## Not Implemented

- **Feature 5 (Rarity Analysis)**: Anomaly detection needs careful statistical thresholds.
- **Feature 6 (Leaderboard)**: Lower priority; no downstream dependencies.
- **Feature 7 (Catch Tracking)**: Most isolated feature; safest to defer.
