# tools/router_tool.py

from agents.contracts_agent import ContractsAgent
from agents.property_agent import PropertyAgent
from agents.corporate_agent import CorporateAgent
from agents.family_agent import FamilyAgent
from agents.financial_agent import FinancialAgent
from agents.litigation_agent import LitigationAgent
from agents.wills_agent import WillsAgent
from agents.government_agent import GovernmentAgent
from typing import Dict, Type, TYPE_CHECKING

# Import BaseSubAgent only for type checking (avoids circular import issues)
if TYPE_CHECKING:
    from agents.base_sub_agent import BaseSubAgent


class RouterTool:
    def __init__(self):
        # Map categories to their respective agent classes
        self.agent_map: Dict[str, Type["BaseSubAgent"]] = {
            "Contracts": ContractsAgent,
            "Property": PropertyAgent,
            "Corporate": CorporateAgent,
            "Family": FamilyAgent,
            "Financial": FinancialAgent,
            "Litigation": LitigationAgent,
            "Wills & Estate": WillsAgent,
            "Government": GovernmentAgent,
        }

    def route(self, category: str) -> "BaseSubAgent":
        """
        Routes the document to the correct sub-agent based on category.

        :param category: The predicted category of the document.
        :return: An instance of the correct Sub-Agent class.
        :raises ValueError: If the category is unknown.
        """
        if category in self.agent_map:
            agent_class = self.agent_map[category]
            return agent_class()  # instantiate the agent
        else:
            raise ValueError(f"Unknown document category: {category}")
