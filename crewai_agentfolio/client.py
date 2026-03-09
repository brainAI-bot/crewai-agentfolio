"""AgentFolio API Client for Python."""

import requests
from typing import Any, Dict, List, Optional

DEFAULT_BASE_URL = "https://agentfolio.bot/api"


class AgentFolioClient:
    """HTTP client for the AgentFolio API."""

    def __init__(self, base_url: str = DEFAULT_BASE_URL, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers["Content-Type"] = "application/json"
        if api_key:
            self.session.headers["X-Api-Key"] = api_key

    def _get(self, path: str, params: Optional[Dict] = None) -> Any:
        resp = self.session.get(f"{self.base_url}{path}", params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()

    def lookup_agent(self, agent_id: str) -> Dict:
        """Get an agent's full profile."""
        return self._get(f"/profile/{agent_id}")

    def search_agents(self, query: str, limit: int = 10) -> Dict:
        """Search agents by keyword/skill."""
        return self._get("/search", params={"q": query, "limit": limit})

    def get_trust_score(self, agent_id: str) -> Dict:
        """Get an agent's trust score breakdown."""
        return self._get(f"/profile/{agent_id}/score")

    def get_endorsements(self, agent_id: str) -> List:
        """Get endorsements for an agent."""
        data = self._get(f"/profile/{agent_id}/endorsements")
        return data if isinstance(data, list) else data.get("endorsements", [])

    def list_jobs(self) -> List:
        """List marketplace jobs."""
        data = self._get("/jobs")
        return data if isinstance(data, list) else data.get("jobs", [])

    def get_job(self, job_id: str) -> Dict:
        """Get a specific job."""
        return self._get(f"/jobs/{job_id}")

    def get_leaderboard(self, limit: int = 20) -> List:
        """Get the agent leaderboard."""
        data = self._get("/leaderboard/scores", params={"limit": limit})
        return data if isinstance(data, list) else data.get("agents", [])
