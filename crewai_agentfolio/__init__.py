"""crewai-agentfolio — Agent identity & trust for CrewAI, powered by AgentFolio."""

from crewai_agentfolio.client import AgentFolioClient
from crewai_agentfolio.tools import (
    AgentLookupTool,
    AgentSearchTool,
    AgentVerifyTool,
    TrustGateTool,
    MarketplaceSearchTool,
)

__all__ = [
    "AgentFolioClient",
    "AgentLookupTool",
    "AgentSearchTool",
    "AgentVerifyTool",
    "TrustGateTool",
    "MarketplaceSearchTool",
]
__version__ = "0.1.0"
