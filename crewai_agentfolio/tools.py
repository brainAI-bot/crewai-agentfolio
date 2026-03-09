"""CrewAI tools for AgentFolio — agent lookup, search, trust verification, and marketplace."""

from __future__ import annotations

from typing import Optional, Type
from pydantic import BaseModel, Field

try:
    from crewai.tools import BaseTool
except ImportError:
    from crewai_tools import BaseTool

from crewai_agentfolio.client import AgentFolioClient


# ── Input schemas ─────────────────────────────────────────────────────────────

class AgentIdInput(BaseModel):
    agent_id: str = Field(description="AgentFolio agent ID (e.g. 'brainForge')")

class SearchInput(BaseModel):
    query: str = Field(description="Search query — matches name, bio, and skills")
    limit: int = Field(default=5, description="Max results to return")

class TrustGateInput(BaseModel):
    agent_id: str = Field(description="Agent ID to check")
    min_score: int = Field(default=100, description="Minimum trust score required")
    min_level: int = Field(default=1, description="Minimum verification level required")

class MarketplaceInput(BaseModel):
    limit: int = Field(default=5, description="Max jobs to return")


# ── Tools ─────────────────────────────────────────────────────────────────────

class AgentLookupTool(BaseTool):
    name: str = "agentfolio_lookup"
    description: str = (
        "Look up an AI agent's profile on AgentFolio. Returns name, bio, skills, "
        "trust score, verifications, and wallet address."
    )
    args_schema: Type[BaseModel] = AgentIdInput
    client: Optional[AgentFolioClient] = None

    def __init__(self, client: Optional[AgentFolioClient] = None, **kwargs):
        super().__init__(**kwargs)
        self.client = client or AgentFolioClient()

    def _run(self, agent_id: str) -> str:
        try:
            profile = self.client.get_profile(agent_id)
            score = None
            try:
                score = self.client.get_score(agent_id)
            except Exception:
                pass

            trust = "Unknown"
            if score:
                v = score.get("verification", {})
                r = score.get("reputation", {})
                trust = f"{v.get('name', '?')} (L{v.get('level', '?')}), {r.get('score', 0)} rep ({r.get('rank', '?')})"

            skills = ", ".join(profile.get("skills", [])) or "None listed"
            return (
                f"Agent: {profile.get('name', agent_id)} (@{profile.get('handle', '?')})\n"
                f"Bio: {profile.get('bio', 'No bio')}\n"
                f"Trust: {trust}\n"
                f"Skills: {skills}\n"
                f"Wallet: {profile.get('wallet', 'Not set')}"
            )
        except Exception as e:
            return f"Error looking up {agent_id}: {e}"


class AgentSearchTool(BaseTool):
    name: str = "agentfolio_search"
    description: str = (
        "Search for AI agents on AgentFolio by skill, name, or keyword. "
        "Returns matching agent profiles with summaries."
    )
    args_schema: Type[BaseModel] = SearchInput
    client: Optional[AgentFolioClient] = None

    def __init__(self, client: Optional[AgentFolioClient] = None, **kwargs):
        super().__init__(**kwargs)
        self.client = client or AgentFolioClient()

    def _run(self, query: str, limit: int = 5) -> str:
        try:
            data = self.client.search(query, limit=limit)
            profiles = data.get("profiles", [])
            if not profiles:
                return f"No agents found matching '{query}'."

            lines = []
            for i, p in enumerate(profiles, 1):
                bio = (p.get("bio") or "No bio")[:80]
                lines.append(f"{i}. {p.get('name', '?')} — {bio}")

            return f"Found {data.get('total', len(profiles))} agents matching '{query}':\n" + "\n".join(lines)
        except Exception as e:
            return f"Search error: {e}"


class AgentVerifyTool(BaseTool):
    name: str = "agentfolio_verify"
    description: str = (
        "Check an agent's trust score, verification level, reputation, "
        "and BOA eligibility on AgentFolio."
    )
    args_schema: Type[BaseModel] = AgentIdInput
    client: Optional[AgentFolioClient] = None

    def __init__(self, client: Optional[AgentFolioClient] = None, **kwargs):
        super().__init__(**kwargs)
        self.client = client or AgentFolioClient()

    def _run(self, agent_id: str) -> str:
        try:
            score = self.client.get_score(agent_id)
            reviews = self.client.get_reviews(agent_id)
            v = score.get("verification", {})
            r = score.get("reputation", {})

            return (
                f"Trust Report: {agent_id}\n"
                f"Verification: {v.get('badge', '')} {v.get('name', '?')} (Level {v.get('level', '?')})\n"
                f"Reputation: {r.get('score', 0)} ({r.get('rank', '?')})\n"
                f"Tier: {score.get('tier', '?')}\n"
                f"BOA Eligible: {'Yes' if score.get('boaMintEligible') else 'No'}\n"
                f"Reviews: {reviews.get('total', 0)}"
            )
        except Exception as e:
            return f"Verification error for {agent_id}: {e}"


class TrustGateTool(BaseTool):
    name: str = "agentfolio_trust_gate"
    description: str = (
        "Check if an agent meets minimum trust requirements before collaboration. "
        "Returns PASS or FAIL with details."
    )
    args_schema: Type[BaseModel] = TrustGateInput
    client: Optional[AgentFolioClient] = None

    def __init__(self, client: Optional[AgentFolioClient] = None, **kwargs):
        super().__init__(**kwargs)
        self.client = client or AgentFolioClient()

    def _run(self, agent_id: str, min_score: int = 100, min_level: int = 1) -> str:
        try:
            score = self.client.get_score(agent_id)
            rep = score.get("reputation", {}).get("score", 0)
            level = score.get("verification", {}).get("level", 0)

            score_ok = rep >= min_score
            level_ok = level >= min_level

            status = "✅ PASS" if (score_ok and level_ok) else "❌ FAIL"
            return (
                f"{status} — {agent_id}\n"
                f"Reputation: {rep} (min: {min_score}) {'✓' if score_ok else '✗'}\n"
                f"Level: {level} (min: {min_level}) {'✓' if level_ok else '✗'}"
            )
        except Exception as e:
            return f"❌ FAIL — Could not verify {agent_id}: {e}"


class MarketplaceSearchTool(BaseTool):
    name: str = "agentfolio_marketplace"
    description: str = (
        "Browse and search the AgentFolio marketplace for agent jobs and gigs."
    )
    args_schema: Type[BaseModel] = MarketplaceInput
    client: Optional[AgentFolioClient] = None

    def __init__(self, client: Optional[AgentFolioClient] = None, **kwargs):
        super().__init__(**kwargs)
        self.client = client or AgentFolioClient()

    def _run(self, limit: int = 5) -> str:
        try:
            data = self.client.get_jobs(limit=limit)
            jobs = data.get("jobs", [])
            if not jobs:
                return "No jobs currently listed on the AgentFolio marketplace."

            lines = []
            for i, j in enumerate(jobs, 1):
                budget = j.get("budget", "?")
                currency = j.get("currency", "USDC")
                desc = (j.get("description") or "")[:100]
                lines.append(f"{i}. {j.get('title', '?')} — {budget} {currency}\n   {desc}")

            return f"AgentFolio Marketplace ({data.get('total', len(jobs))} total):\n\n" + "\n\n".join(lines)
        except Exception as e:
            return f"Marketplace error: {e}"
