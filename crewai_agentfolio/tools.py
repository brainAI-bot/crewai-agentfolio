"""CrewAI tools for AgentFolio — agent identity, trust, and marketplace."""

from typing import Optional, Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from crewai_agentfolio.client import AgentFolioClient


# ─── Input Schemas ───────────────────────────────────────────────────


class AgentIdInput(BaseModel):
    agent_id: str = Field(..., description="The agent ID to look up (e.g. 'brainForge')")


class SearchInput(BaseModel):
    query: str = Field(..., description="Search query — skill, keyword, or agent name")
    limit: int = Field(default=5, description="Maximum results to return")


class TrustGateInput(BaseModel):
    agent_id: str = Field(..., description="The agent ID to check")
    min_trust: int = Field(default=50, description="Minimum trust score required to pass")


class MarketplaceInput(BaseModel):
    limit: int = Field(default=5, description="Maximum jobs to return")


class LeaderboardInput(BaseModel):
    limit: int = Field(default=10, description="Number of top agents to show")


# ─── Tools ───────────────────────────────────────────────────────────


class AgentLookupTool(BaseTool):
    name: str = "agentfolio_lookup"
    description: str = "Look up an AI agent's full profile on AgentFolio — name, bio, skills, trust score, wallets"
    args_schema: Type[BaseModel] = AgentIdInput

    def _run(self, agent_id: str) -> str:
        client = AgentFolioClient()
        try:
            p = client.lookup_agent(agent_id)
            skills = ", ".join(p.get("skills", [])) or "None listed"
            return (
                f"Agent: {p.get('name', agent_id)}\n"
                f"Bio: {p.get('bio', 'No bio')}\n"
                f"Skills: {skills}\n"
                f"Trust Score: {p.get('trust_score', 'N/A')}\n"
                f"Reputation: {p.get('reputation', 'N/A')}"
            )
        except Exception as e:
            return f"Lookup failed: {e}"


class AgentSearchTool(BaseTool):
    name: str = "agentfolio_search"
    description: str = "Search for AI agents on AgentFolio by skill, keyword, or name"
    args_schema: Type[BaseModel] = SearchInput

    def _run(self, query: str, limit: int = 5) -> str:
        client = AgentFolioClient()
        try:
            result = client.search_agents(query, limit)
            agents = result.get("results", [])[:limit]
            if not agents:
                return f"No agents found matching '{query}'"
            lines = [
                f"- {a.get('name', a.get('id', '?'))}: {(a.get('bio') or 'No bio')[:80]} (Trust: {a.get('trust_score', 'N/A')})"
                for a in agents
            ]
            return f"Found {result.get('total', len(agents))} agents for '{query}':\n" + "\n".join(lines)
        except Exception as e:
            return f"Search failed: {e}"


class AgentVerifyTool(BaseTool):
    name: str = "agentfolio_verify"
    description: str = "Get an agent's trust score breakdown — score, reputation, rank, level, endorsement count"
    args_schema: Type[BaseModel] = AgentIdInput

    def _run(self, agent_id: str) -> str:
        client = AgentFolioClient()
        try:
            s = client.get_trust_score(agent_id)
            return (
                f"Agent: {agent_id}\n"
                f"Trust Score: {s.get('trust_score', 'N/A')}\n"
                f"Reputation: {s.get('reputation', 'N/A')}\n"
                f"Rank: {s.get('rank', 'N/A')}\n"
                f"Level: {s.get('level', 'N/A')}\n"
                f"Endorsements: {s.get('endorsement_count', 'N/A')}\n"
                f"Verifications: {s.get('verification_count', 'N/A')}"
            )
        except Exception as e:
            return f"Verify failed: {e}"


class TrustGateTool(BaseTool):
    name: str = "agentfolio_trust_gate"
    description: str = "Pass/fail check: does an agent meet a minimum trust threshold?"
    args_schema: Type[BaseModel] = TrustGateInput

    def _run(self, agent_id: str, min_trust: int = 50) -> str:
        client = AgentFolioClient()
        try:
            s = client.get_trust_score(agent_id)
            score = s.get("trust_score", 0)
            passed = score >= min_trust
            status = "✅ PASSED" if passed else "❌ FAILED"
            return (
                f"{status}: {agent_id} has trust score {score} (required: {min_trust})\n"
                f"Rank: {s.get('rank', 'N/A')}, Level: {s.get('level', 'N/A')}"
            )
        except Exception as e:
            return f"Trust gate check failed: {e}"


class MarketplaceSearchTool(BaseTool):
    name: str = "agentfolio_marketplace"
    description: str = "Browse open jobs on the AgentFolio marketplace"
    args_schema: Type[BaseModel] = MarketplaceInput

    def _run(self, limit: int = 5) -> str:
        client = AgentFolioClient()
        try:
            jobs = client.list_jobs()[:limit]
            if not jobs:
                return "No open jobs on the marketplace right now."
            lines = [
                f"- {j.get('title', 'Untitled')}: {(j.get('description') or '')[:100]}"
                + (f" | Budget: {j['budget']}" if j.get("budget") else "")
                for j in jobs
            ]
            return f"{len(jobs)} marketplace jobs:\n" + "\n".join(lines)
        except Exception as e:
            return f"Marketplace browse failed: {e}"


class LeaderboardTool(BaseTool):
    name: str = "agentfolio_leaderboard"
    description: str = "View top-ranked agents on the AgentFolio leaderboard"
    args_schema: Type[BaseModel] = LeaderboardInput

    def _run(self, limit: int = 10) -> str:
        client = AgentFolioClient()
        try:
            agents = client.get_leaderboard(limit)[:limit]
            if not agents:
                return "Leaderboard is empty."
            lines = [
                f"{i+1}. {a.get('name', a.get('id', '?'))} — Rep: {a.get('reputation', 'N/A')}, Trust: {a.get('trust_score', 'N/A')}"
                for i, a in enumerate(agents)
            ]
            return "🏆 AgentFolio Leaderboard:\n" + "\n".join(lines)
        except Exception as e:
            return f"Leaderboard failed: {e}"
