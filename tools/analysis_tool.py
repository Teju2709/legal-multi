# legal-multiagent/tools/analysis_tools.py
from abc import ABC, abstractmethod
from typing import Dict, List

class BaseAnalysisTools(ABC):
    """
    Abstract base class for all sub-agent analysis tools.
    Each sub-agent will implement these methods with domain-specific logic.
    """

    @abstractmethod
    async def classify_subtype(self, text: str) -> str:
        """Identifies the specific subtype of the document (e.g., NDA, Lease)."""
        pass

    @abstractmethod
    async def generate_summary(self, text: str, language: str) -> str:
        """Generates a plain-language summary of the document."""
        pass

    @abstractmethod
    async def extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extracts key clauses and sections from the document."""
        pass

    @abstractmethod
    async def assess_risks(self, text: str, clauses: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Identifies and assesses potential risks or unfavorable terms."""
        pass

    @abstractmethod
    async def generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Provides actionable suggestions or negotiation points."""
        pass