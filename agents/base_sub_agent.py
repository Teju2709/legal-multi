# agents/base_sub_agent.py

from typing import List, Dict

class BaseSubAgent:
    """
    Abstract base class for all domain-specific sub-agents.
    Provides common structure for initialization and analysis.
    """

    def __init__(self, name: str, category: str, subtypes: List[str]):
        self.name = name
        self.category = category
        self.subtypes = subtypes
        self.tools: Dict[str, any] = {}
        self._initialize_tools()

    def _initialize_tools(self):
        """Initialize tools specific to the sub-agent (to be overridden)."""
        raise NotImplementedError("Subclasses must implement _initialize_tools")

    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate a summary of the document (to be overridden)."""
        raise NotImplementedError("Subclasses must implement _generate_summary")

    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key clauses from the document (to be overridden)."""
        raise NotImplementedError("Subclasses must implement _extract_clauses")

    async def _assess_risks(self, text: str, clauses: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Assess risks (to be overridden)."""
        raise NotImplementedError("Subclasses must implement _assess_risks")

    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate negotiation points (to be overridden)."""
        raise NotImplementedError("Subclasses must implement _generate_negotiation_points")

    async def _get_domain_keywords(self) -> List[str]:
        """Get keywords for classification (to be overridden)."""
        raise NotImplementedError("Subclasses must implement _get_domain_keywords")
