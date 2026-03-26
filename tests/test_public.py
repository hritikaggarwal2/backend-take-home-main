"""
Public test suite for the PokéTracker API.
"""

import pytest


# ============================================================
# Trainer & Ranger Registration
# ============================================================

class TestTrainerRegistration:
    def test_create_trainer(self, client):
        response = client.post("/trainers", json={
            "name": "Trainer Red",
            "email": "red@pokemon-league.org",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Trainer Red"
        assert data["email"] == "red@pokemon-league.org"
        assert "id" in data

    def test_get_trainer(self, client, sample_trainer):
        response = client.get(f"/trainers/{sample_trainer['id']}")
        assert response.status_code == 200
        assert response.json()["name"] == sample_trainer["name"]

    def test_get_trainer_not_found(self, client):
        response = client.get("/trainers/nonexistent-uuid")
        assert response.status_code == 404


class TestRangerRegistration:
    def test_create_ranger(self, client):
        response = client.post("/rangers", json={
            "name": "Ranger Ash",
            "email": "ash@pokemon-institute.org",
            "specialization": "Electric",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Ranger Ash"
        assert data["specialization"] == "Electric"
        assert "id" in data

    def test_get_ranger(self, client, sample_ranger):
        response = client.get(f"/rangers/{sample_ranger['id']}")
        assert response.status_code == 200
        assert response.json()["name"] == sample_ranger["name"]

    def test_get_ranger_not_found(self, client):
        response = client.get("/rangers/nonexistent-uuid")
        assert response.status_code == 404


# ============================================================
# User Lookup
# ============================================================

class TestUserLookup:
    def test_lookup_trainer_by_name(self, client, sample_trainer):
        response = client.get("/users/lookup", params={"name": sample_trainer["name"]})
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_trainer["id"]
        assert data["role"] == "trainer"

    def test_lookup_ranger_by_name(self, client, sample_ranger):
        response = client.get("/users/lookup", params={"name": sample_ranger["name"]})
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_ranger["id"]
        assert data["role"] == "ranger"

    def test_lookup_not_found(self, client):
        response = client.get("/users/lookup", params={"name": "Nobody"})
        assert response.status_code == 404


# ============================================================
# Pokédex
# ============================================================

class TestPokedex:
    def test_list_pokemon(self, client, sample_pokemon):
        response = client.get("/pokedex")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == len(sample_pokemon)

    def test_get_pokemon_by_id(self, client, sample_pokemon):
        response = client.get("/pokedex/25")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Pikachu"
        assert data["type1"] == "Electric"

    def test_get_pokemon_not_found(self, client, sample_pokemon):
        response = client.get("/pokedex/999")
        assert response.status_code == 404

    def test_get_pokemon_by_region(self, client, sample_pokemon):
        response = client.get("/pokedex/kanto")
        assert response.status_code == 200
        data = response.json()
        # All sample Gen 1 pokemon
        assert len(data) > 0
        for p in data:
            assert p["generation"] == 1

    def test_search_pokemon(self, client, sample_pokemon):
        response = client.get("/pokedex/search", params={"name": "char"})
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(p["name"] == "Charmander" for p in data)


# ============================================================
# Sightings (Basic CRUD)
# ============================================================

class TestSightings:
    def test_create_sighting(self, client, sample_pokemon, sample_ranger):
        response = client.post(
            "/sightings",
            json={
                "pokemon_id": 1,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "sunny",
                "time_of_day": "morning",
                "height": 0.7,
                "weight": 6.9,
                "is_shiny": False,
                "notes": "Spotted in tall grass",
            },
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["pokemon_id"] == 1
        assert data["region"] == "Kanto"
        assert data["ranger_id"] == sample_ranger["id"]
        assert data["is_confirmed"] is False

    def test_create_sighting_requires_ranger(self, client, sample_pokemon, sample_trainer):
        """Trainers should not be able to log sightings."""
        response = client.post(
            "/sightings",
            json={
                "pokemon_id": 1,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "sunny",
                "time_of_day": "morning",
                "height": 0.7,
                "weight": 6.9,
            },
            headers={"X-User-ID": sample_trainer["id"]},
        )
        assert response.status_code == 403

    def test_create_sighting_requires_auth(self, client, sample_pokemon):
        """Sightings require X-User-ID header."""
        response = client.post(
            "/sightings",
            json={
                "pokemon_id": 1,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "sunny",
                "time_of_day": "morning",
                "height": 0.7,
                "weight": 6.9,
            },
        )
        assert response.status_code == 401

    def test_create_sighting_invalid_weather(self, client, sample_pokemon, sample_ranger):
        response = client.post(
            "/sightings",
            json={
                "pokemon_id": 1,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "tornado",
                "time_of_day": "morning",
                "height": 0.7,
                "weight": 6.9,
            },
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert response.status_code == 422

    def test_get_sighting(self, client, sample_sighting):
        response = client.get(f"/sightings/{sample_sighting['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_sighting["id"]

    def test_get_sighting_not_found(self, client):
        response = client.get("/sightings/nonexistent-id")
        assert response.status_code == 404

    def test_delete_sighting(self, client, sample_sighting, sample_ranger):
        sighting_id = sample_sighting["id"]
        response = client.delete(
            f"/sightings/{sighting_id}",
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert response.status_code == 200

        # Verify it's gone
        response = client.get(f"/sightings/{sighting_id}")
        assert response.status_code == 404

    def test_delete_sighting_wrong_ranger(self, client, sample_sighting, second_ranger):
        """A ranger cannot delete another ranger's sighting."""
        response = client.delete(
            f"/sightings/{sample_sighting['id']}",
            headers={"X-User-ID": second_ranger["id"]},
        )
        assert response.status_code == 403


class TestRangerSightings:
    def test_get_ranger_sightings(self, client, sample_sighting, sample_ranger):
        response = client.get(f"/rangers/{sample_ranger['id']}/sightings")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["ranger_id"] == sample_ranger["id"]

    def test_get_ranger_sightings_not_found(self, client):
        response = client.get("/rangers/nonexistent-uuid/sightings")
        assert response.status_code == 404


# ============================================================
# Candidate-Written Tests
# ============================================================
#
# INSTRUCTIONS: Write tests for the scenarios described below.
# Each test class has a docstring explaining what you should test.
# You should write at least 2-3 tests per class.
#
# These tests factor into your evaluation — we're looking for:
# - Correct use of the test fixtures (client, sample_pokemon, etc.)
# - Coverage of both happy paths and error cases
# - Assertions that verify meaningful behavior, not just status codes
#
# You may add helper fixtures in conftest.py if needed.

class TestCandidateSightingFilters:
    """
    Write tests for the GET /sightings endpoint (Feature 1).

    Test that the endpoint supports:
    - Pagination (limit and offset query params)
    - At least two different filters (e.g., region, weather, pokemon_id)
    - Combining multiple filters narrows results correctly
    - The response includes both the page of results and the total count
    """
    def _create_sighting(self, client, ranger_id, **overrides):
        payload = {
            "pokemon_id": 1,
            "region": "Kanto",
            "route": "Route 1",
            "date": "2026-03-26T00:00:00",
            "weather": "sunny",
            "time_of_day": "morning",
            "height": 0.7,
            "weight": 6.9,
            "is_shiny": False,
            "notes": "Spotted in tall grass",
        }
        payload.update(overrides)
        return client.post(
            "/sightings",
            json=payload,
            headers={"X-User-ID": ranger_id},
        )

    def test_pagination_limit_and_offset(self, client, sample_pokemon, sample_ranger):
        """Pagination returns correct data based on limit and offset."""
        for i in range(10):
            self._create_sighting(client, sample_ranger["id"])
            
        # First page
        resp = client.get("/sightings", params={"limit": 4, "offset": 0})
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 10
        assert len(data["results"]) == 4

        # Second page
        resp2 = client.get("/sightings", params={"limit": 4, "offset": 4})
        data2 = resp2.json()
        assert data2["total"] == 10
        assert len(data2["results"]) == 4

        # Third page (remaining)
        resp3 = client.get("/sightings", params={"limit": 4, "offset": 8})
        data3 = resp3.json()
        assert len(data3["results"]) == 2

    def test_filter_by_region(self, client, sample_pokemon, sample_ranger):
        """Filtering by region returns correct matching sightings."""
        self._create_sighting(client, sample_ranger["id"], region="Kanto")
        self._create_sighting(client, sample_ranger["id"], region="Johto")

        resp = client.get("/sightings")
        data = resp.json()
        assert data["total"] == 2

        resp2 = client.get("/sightings", params={"region": "Kanto"})
        data = resp2.json()
        assert data["total"] == 1
        assert all(s["region"] == "Kanto" for s in data["results"])

    def test_filter_by_weather(self, client, sample_pokemon, sample_ranger):
        """Filtering by weather returns correct matching sightings."""
        self._create_sighting(client, sample_ranger["id"], weather="rainy")
        self._create_sighting(client, sample_ranger["id"], weather="rainy", region="Johto")
        self._create_sighting(client, sample_ranger["id"], weather="sunny")
        self._create_sighting(client, sample_ranger["id"], weather="windy")

        resp = client.get("/sightings", params={"weather": "gloomy"})
        data = resp.json()
        assert data["total"] == 0

        resp = client.get("/sightings", params={"weather": "rainy"})
        data = resp.json()
        assert data["total"] == 2
        assert all(s["weather"] == "rainy" for s in data["results"])

    def test_combined_filters(self, client, sample_pokemon, sample_ranger):
        """Combining multiple filters returns correct matching sightings."""
        self._create_sighting(client, sample_ranger["id"], region="Kanto", weather="sunny")
        self._create_sighting(client, sample_ranger["id"], region="Kanto", weather="rainy")
        self._create_sighting(client, sample_ranger["id"], region="Johto", route="Route 29", weather="sunny")

        resp = client.get("/sightings", params={"region": "Kanto", "weather": "sunny"})
        data = resp.json()
        assert data["total"] == 1
        assert data["results"][0]["region"] == "Kanto"
        assert data["results"][0]["weather"] == "sunny"

    def test_includes_total_and_items(self, client, sample_pokemon, sample_ranger):
        """Response correctly includes 'total' and 'results' keys."""
        resp = client.get("/sightings")
        data = resp.json()
        assert "total" in data
        assert "results" in data


class TestCandidateCampaignLifecycle:
    """
    Write tests for the campaign lifecycle (Feature 2).

    Test that:
    - A campaign starts in 'draft' status
    - Transitions move the campaign forward through the lifecycle
    - A sighting can be added to an active campaign
    - A sighting CANNOT be added to a non-active campaign (draft, completed, archived)
    - Sightings tied to a completed campaign are locked (cannot be deleted)
    """
    def _create_campaign(self, client, ranger_id, **overrides):
        payload = {
            "name": "Kanto Survey",
            "description": "Survey of Kanto region",
            "region": "Kanto",
            "start_date": "2025-06-01T00:00:00",
            "end_date": "2025-07-01T00:00:00",
        }
        payload.update(overrides)
        return client.post(
            "/campaigns",
            json=payload,
            headers={"X-User-ID": ranger_id},
        )

    def _transition(self, client, campaign_id, status, ranger_id):
        return client.post(
            f"/campaigns/{campaign_id}/transition",
            json={"status": status},
            headers={"X-User-ID": ranger_id},
        )

    def test_campaign_starts_in_draft(self, client, sample_ranger):
        resp = self._create_campaign(client, sample_ranger["id"])
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "draft"
        assert data["name"] == "Kanto Survey"
        assert "id" in data

    def test_lifecycle_transitions(self, client, sample_ranger):
        resp = self._create_campaign(client, sample_ranger["id"])
        cid = resp.json()["id"]

        resp = self._transition(client, cid, "active", sample_ranger["id"])
        assert resp.status_code == 200
        assert resp.json()["status"] == "active"

        resp = self._transition(client, cid, "completed", sample_ranger["id"])
        assert resp.status_code == 200
        assert resp.json()["status"] == "completed"

        resp = self._transition(client, cid, "archived", sample_ranger["id"])
        assert resp.status_code == 200
        assert resp.json()["status"] == "archived"

    def test_sighting_added_to_active_campaign(self, client, sample_pokemon, sample_ranger):
        resp = self._create_campaign(client, sample_ranger["id"])
        cid = resp.json()["id"]
        self._transition(client, cid, "active", sample_ranger["id"])

        resp = client.post(
            "/sightings",
            json={
                "pokemon_id": 25,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "sunny",
                "time_of_day": "morning",
                "height": 0.4,
                "weight": 6.0,
                "campaign_id": cid,
            },
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert resp.status_code == 200
        assert resp.json()["campaign_id"] == cid

    def test_sighting_added_to_non_active_campaign(self, client, sample_pokemon, sample_ranger):
        resp = self._create_campaign(client, sample_ranger["id"])
        cid = resp.json()["id"]

        # Draft state
        resp = client.post(
            "/sightings",
            json={
                "pokemon_id": 25,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "sunny",
                "time_of_day": "morning",
                "height": 0.4,
                "weight": 6.0,
                "campaign_id": cid,
            },
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert resp.status_code == 400
        
        self._transition(client, cid, "active", sample_ranger["id"])
        self._transition(client, cid, "completed", sample_ranger["id"])

        # Completed state
        resp = client.post(
            "/sightings",
            json={
                "pokemon_id": 25,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "sunny",
                "time_of_day": "morning",
                "height": 0.4,
                "weight": 6.0,
                "campaign_id": cid,
            },
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert resp.status_code == 400

    def test_sighting_locked_after_campaign_completed(self, client, sample_pokemon, sample_ranger):
        resp = self._create_campaign(client, sample_ranger["id"])
        cid = resp.json()["id"]
        self._transition(client, cid, "active", sample_ranger["id"])

        resp = client.post(
            "/sightings",
            json={
                "pokemon_id": 25,
                "region": "Kanto",
                "route": "Route 1",
                "date": "2025-06-15T10:30:00",
                "weather": "sunny",
                "time_of_day": "morning",
                "height": 0.4,
                "weight": 6.0,
                "campaign_id": cid,
            },
            headers={"X-User-ID": sample_ranger["id"]},
        )

        self._transition(client, cid, "completed", sample_ranger["id"])

        sighting_id = resp.json()["id"]
        resp = client.delete(
            f"/sightings/{sighting_id}",
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert resp.status_code == 400


class TestCandidateConfirmation:
    """
    Write tests for the peer confirmation system (Feature 3).

    Test that:
    - A ranger can confirm another ranger's sighting
    - A ranger cannot confirm their own sighting
    - A sighting cannot be confirmed more than once
    - Only rangers (not trainers) can confirm sightings
    """
    def test_confirm_sighting(self, client, sample_sighting, second_ranger):
        """Ranger can confirm a peer's sighting and the confirmation is recorded."""
        sighting_id = sample_sighting["id"]
        resp = client.post(
            f"/sightings/{sighting_id}/confirm",
            headers={"X-User-ID": second_ranger["id"]},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["sighting_id"] == sighting_id
        assert data["confirmed_by"] == second_ranger["id"]
        assert "confirmed_at" in data

        sighting_resp = client.get(f"/sightings/{sighting_id}")
        assert sighting_resp.json()["is_confirmed"] is True

    def test_confirm_own_sighting(self, client, sample_sighting, sample_ranger):
        """Ranger cannot confirm their own sighting."""
        resp = client.post(
            f"/sightings/{sample_sighting['id']}/confirm",
            headers={"X-User-ID": sample_ranger["id"]},
        )
        assert resp.status_code == 403
        assert "own sighting" in resp.json()["detail"].lower()

    def test_confirmed_sighting_twice(self, client, sample_sighting, sample_ranger, second_ranger, third_ranger):
        """Sightings can only be confirmed once."""
        sighting_id = sample_sighting["id"]

        resp = client.post(
            f"/sightings/{sighting_id}/confirm",
            headers={"X-User-ID": second_ranger["id"]},
        )
        assert resp.status_code == 200

        resp2 = client.post(
            f"/sightings/{sighting_id}/confirm",
            headers={"X-User-ID": third_ranger["id"]},
        )
        assert resp2.status_code == 409

    def test_trainer_cannot_confirm_sighting(self, client, sample_sighting, sample_trainer):
        """Trainers should not be able to confirm sightings."""
        resp = client.post(
            f"/sightings/{sample_sighting['id']}/confirm",
            headers={"X-User-ID": sample_trainer["id"]},
        )
        assert resp.status_code == 403
