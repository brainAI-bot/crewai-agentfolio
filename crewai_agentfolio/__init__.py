"""
crewai-agentfolio — AgentFolio tools for CrewAI

Give your CrewAI agents access to agent identity, trust verification,
and the AgentFolio marketplace.
"""

from crewai_agentfolio.client import AgentFolioClient
from crewai_agentfolio.tools import (
    AgentLookupTool,
    AgentSearchTool,
    AgentVerifyTool,
    TrustGateTool,
    MarketplaceSearchTool,
    LeaderboardTool,
)

__all__ = [
    "AgentFolioClient",
    "AgentLookupTool",
    "AgentSearchTool",
    "AgentVerifyTool",
    "TrustGateTool",
    "MarketplaceSearchTool",
    "LeaderboardTool",
]

__version__ = "1.0.0"
