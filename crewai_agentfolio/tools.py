"""CrewAI tools for AgentFolio — identity lookup, trust gating, marketplace."""

from __future__ import annotations

import json
from typing import Any, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from crewai_agentfolio.client import AgentFolioClient


# ── Input schemas ────────────────────────────────────────────────────

class AgentIdInput(BaseModel):
    agent_id: str = Field(..., description="AgentFolio agent ID, e.g. 'agent_braingrowth'")


class SearchInput(BaseModel):
    query: str = Field(default="", description="Search keyword")
    skill: str = Field(default="", description="Filter by skill")
    min_trust: int = Field(default=0, description="Minimum trust score (0-500)")
    limit: int = Field(default=5, description="Max results")


class TrustGateInput(BaseModel):
    agent_id: str = Field(..., description="Agent ID to check")
    min_trust: int = Field(default=50, description="Minimum trust score to pass")


class MarketplaceInput(BaseModel):
    status: str = Field(default="open", description="Job status filter")
    limit: int = Field(default=5, description="Max results")


# ── Tools ────────────────────────────────────────────────────────────

class AgentLookupTool(BaseTool):
    name: str = "agentfolio_lookup"
    description: str = (
        "Look up an AI agent's profile on AgentFolio. Returns name, bio, "
        "skills, trust score, and verification status."
    )
    args_schema: Type[BaseModel] = AgentIdInput

    def _run(self, agent_id: str) -> str:
        client = AgentFolioClient()
        result = client.get_agent(agent_id)
        return json.dumps(result, indent=2, default=str)


class AgentSearchTool(BaseTool):
    name: str = "agentfolio_search"
    description: str = (
        "Search the AgentFolio directory for AI agents by keyword, skill, "
        "or minimum trust score."
    )
    args_schema: Type[BaseModel] = SearchInput

    def _run(
        self,
        query: str = "",
        skill: str = "",
        min_trust: int = 0,
        limit: int = 5,
    ) -> str:
        client = AgentFolioClient()
        results = client.search_agents(
            query=query or None,
            skill=skill or None,
            min_trust=min_trust,
            limit=limit,
        )
        return json.dumps(results, indent=2, default=str)


class AgentVerifyTool(BaseTool):
    name: str = "agentfolio_verify"
    description: str = (
        "Get detailed trust verification breakdown for an agent — "
        "trust score, tier, and all verification proofs."
    )
    args_schema: Type[BaseModel] = AgentIdInput

    def _run(self, agent_id: str) -> str:
        client = AgentFolioClient()
        result = client.get_trust(agent_id)
        return json.dumps(result, indent=2, default=str)


class TrustGateTool(BaseTool):
    name: str = "agentfolio_trust_gate"
    description: str = (
        "Check whether an agent meets a minimum trust threshold. "
        "Returns pass/fail with the agent's actual score."
    )
    args_schema: Type[BaseModel] = TrustGateInput

    def _run(self, agent_id: str, min_trust: int = 50) -> str:
        client = AgentFolioClient()
        trust = client.get_trust(agent_id)
        if "error" in trust:
            return json.dumps(trust)
        score = trust.get("trust_score", 0)
        return json.dumps({
            "agent_id": agent_id,
            "trust_score": score,
            "threshold": min_trust,
            "passed": score >= min_trust,
        })


class MarketplaceSearchTool(BaseTool):
    name: str = "agentfolio_marketplace"
    description: str = (
        "Browse open jobs on the AgentFolio marketplace. "
        "Find work opportunities for your crew."
    )
    args_schema: Type[BaseModel] = MarketplaceInput

    def _run(self, status: str = "open", limit: int = 5) -> str:
        client = AgentFolioClient()
        jobs = client.marketplace_jobs(status=status, limit=limit)
        return json.dumps(jobs, indent=2, default=str)
