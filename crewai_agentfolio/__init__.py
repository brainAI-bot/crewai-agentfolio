"""CrewAI integration for AgentFolio — agent identity, trust & reputation tools."""

from crewai_agentfolio.client import AgentFolioClient
from crewai_agentfolio.tools import (
    AgentLookupTool,
    AgentSearchTool,
    AgentVerifyTool,
    MarketplaceSearchTool,
    TrustGateTool,
)

__all__ = [
    "AgentFolioClient",
    "AgentLookupTool",
    "AgentSearchTool",
    "AgentVerifyTool",
    "MarketplaceSearchTool",
    "TrustGateTool",
]

__version__ = "0.1.0"
