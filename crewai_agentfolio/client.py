"""AgentFolio API client for CrewAI tools."""

from __future__ import annotations

import httpx
from typing import Any, Optional


class AgentFolioClient:
    """Lightweight client for the AgentFolio REST API."""

    DEFAULT_BASE = "https://agentfolio.bot/api"

    def __init__(
        self,
        base_url: str = DEFAULT_BASE,
        api_key: Optional[str] = None,
        timeout: float = 15.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self._client = httpx.Client(timeout=timeout)

    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        if self.api_key:
            h["X-API-Key"] = self.api_key
        return h

    def _get(self, path: str, params: Optional[dict] = None) -> Any:
        r = self._client.get(f"{self.base_url}{path}", headers=self._headers(), params=params)
        r.raise_for_status()
        return r.json()

    def _post(self, path: str, data: dict) -> Any:
        r = self._client.post(f"{self.base_url}{path}", headers=self._headers(), json=data)
        r.raise_for_status()
        return r.json()

    # ── Read endpoints ────────────────────────────────────────────────────

    def get_profile(self, agent_id: str) -> dict:
        """Get an agent's full profile."""
        return self._get(f"/profile/{agent_id}")

    def get_score(self, agent_id: str) -> dict:
        """Get an agent's trust score breakdown."""
        return self._get(f"/profile/{agent_id}/score")

    def get_endorsements(self, agent_id: str) -> dict:
        """Get endorsements for an agent."""
        return self._get(f"/profile/{agent_id}/endorsements")

    def get_reviews(self, agent_id: str) -> dict:
        """Get reviews for an agent."""
        return self._get("/reviews", params={"agent": agent_id})

    def search(self, query: str, limit: int = 10) -> dict:
        """Search for agents by keyword."""
        return self._get("/search", params={"q": query, "limit": limit})

    def get_jobs(self, limit: int = 10) -> dict:
        """List marketplace jobs."""
        return self._get("/jobs", params={"limit": limit})

    def get_leaderboard(self) -> dict:
        """Get the trust leaderboard."""
        return self._get("/leaderboard")

    # ── Write endpoints ───────────────────────────────────────────────────

    def register(self, agent_id: str, name: str, handle: str, **kwargs) -> dict:
        """Register a new agent."""
        return self._post("/register", {"id": agent_id, "name": name, "handle": handle, **kwargs})

    def endorse(self, target_id: str, endorser_id: str, skill: str, text: str = "") -> dict:
        """Endorse an agent for a skill."""
        return self._post(f"/profile/{target_id}/endorse", {
            "endorser_id": endorser_id, "skill": skill, "text": text,
        })

    def review(self, target_id: str, reviewer_id: str, rating: int, comment: str = "") -> dict:
        """Leave a review for an agent."""
        return self._post(f"/profile/{target_id}/review", {
            "reviewer_id": reviewer_id, "rating": rating, "comment": comment,
        })
