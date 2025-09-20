import asyncio
import logging
from typing import Dict, Any, Optional
from pathlib import Path
import yaml

# Import tools
from tools.ocr_tool import OCRTool
from tools.language_detector import LanguageDetector
from tools.category_classifier import CategoryClassifierTool as CategoryClassifier

from tools.router_tool import RouterTool

# Import sub-agents
from agents.contracts_agent import ContractsAgent
from agents.property_agent import PropertyAgent
from agents.corporate_agent import CorporateAgent
from agents.family_agent import FamilyAgent
from agents.financial_agent import FinancialAgent
from agents.litigation_agent import LitigationAgent
from agents.wills_agent import WillsAgent
from agents.government_agent import GovernmentAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MasterAgent:
    """Master Agent that handles document routing and coordination"""
    
    def __init__(self, config_path: str = "config/agent_config.yaml"):
        """Initialize Master Agent with configuration"""
        self.config = self._load_config(config_path)
        self._initialize_tools()
        self._initialize_sub_agents()
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            logger.warning(f"Config file {config_path} not found. Using default config.")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
        return {
            "agents": {
                "master": {"name": "MasterAgent"},
                "supported_languages": ["english", "hindi", "kannada"],
                "categories": [
                    "Contracts", "Property", "Corporate", "Family",
                    "Financial", "Litigation", "Wills", "Government"
                ]
            },
            "ui": {
                "max_file_size": "10MB",
                "supported_formats": ["pdf", "docx", "png", "jpg", "jpeg"]
            }
        }
    
    def _initialize_tools(self):
        """Initialize all tools"""
        self.tools = {
            "ocr": OCRTool(),
            "language_detector": LanguageDetector(),
            "category_classifier": CategoryClassifier(),
            "router": RouterTool()
        }
        logger.info("Master Agent tools initialized")
    
    def _initialize_sub_agents(self):
        """Initialize all sub-agents"""
        self.sub_agents = {
            "Contracts": ContractsAgent(),
            "Property": PropertyAgent(),
            "Corporate": CorporateAgent(),
            "Family": FamilyAgent(),
            "Financial": FinancialAgent(),
            "Litigation": LitigationAgent(),
            "Wills": WillsAgent(),
            "Government": GovernmentAgent()
        }
        logger.info("Sub-agents initialized")
    
    async def process_document(self, file_path: str, file_type: str) -> Dict[str, Any]:
        """Main processing pipeline for uploaded documents"""
        try:
            logger.info(f"Processing document: {file_path} of type: {file_type}")
            
            # Step 1: Extract text from document
            text = await self._extract_text(file_path, file_type)
            if not text or len(text.strip()) < 10:
                raise ValueError("Insufficient text extracted from document")
            
            # Step 2: Detect language
            language = await self.tools["language_detector"].detect_language(text)
            logger.info(f"Detected language: {language}")
            
            # Step 3: Classify document category
            category = await self.tools["category_classifier"].classify(text)
            logger.info(f"Classified category: {category}")
            
            # Step 4: Route to appropriate sub-agent
            analysis_result = await self._route_to_sub_agent(text, language, category)
            
            # Step 5: Compile final result
            final_result = {
                "status": "success",
                "document_info": {
                    "file_path": file_path,
                    "file_type": file_type,
                    "language": language,
                    "category": category,
                    "text_length": len(text)
                },
                "analysis": analysis_result
            }
            
            logger.info("Document processing completed successfully")
            return final_result
            
        except Exception as e:
            logger.error(f"Error processing document: {str(e)}")
            return {
                "status": "error",
                "error_message": str(e),
                "document_info": {
                    "file_path": file_path,
                    "file_type": file_type
                }
            }
    
    async def _extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text from different file types"""
        if file_type.lower() in ['pdf', 'png', 'jpg', 'jpeg']:
            return await self.tools["ocr"].extract_text(file_path)
        elif file_type.lower() in ['docx', 'doc']:
            return await self._extract_docx_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    async def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX files"""
        try:
            import docx
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {str(e)}")
            raise ValueError(f"Could not extract text from DOCX file: {str(e)}")
    
    async def _route_to_sub_agent(self, text: str, language: str, category: str) -> Dict[str, Any]:
        """Route document to appropriate sub-agent for analysis"""
        if category not in self.sub_agents:
            raise ValueError(f"No sub-agent available for category: {category}")
        
        sub_agent = self.sub_agents[category]
        analysis = await sub_agent.analyze_document(text, language)
        
        return {
            "agent_used": category,
            "analysis_timestamp": asyncio.get_event_loop().time(),
            **analysis
        }
    
    def get_supported_categories(self) -> list:
        """Return list of supported document categories"""
        return list(self.sub_agents.keys())
    
    def get_supported_languages(self) -> list:
        """Return list of supported languages"""
        return self.config["agents"].get("supported_languages", ["english"])
    
    def health_check(self) -> Dict[str, Any]:
        """Perform health check on all components"""
        health_status = {
            "master_agent": "healthy",
            "tools": {},
            "sub_agents": {},
            "timestamp": asyncio.get_event_loop().time()
        }
        
        # Check tools
        for tool_name, tool in self.tools.items():
            try:
                # Basic health check - could be expanded
                health_status["tools"][tool_name] = "healthy"
            except Exception as e:
                health_status["tools"][tool_name] = f"unhealthy: {str(e)}"
        
        # Check sub-agents
        for agent_name, agent in self.sub_agents.items():
            try:
                health_status["sub_agents"][agent_name] = "healthy"
            except Exception as e:
                health_status["sub_agents"][agent_name] = f"unhealthy: {str(e)}"
        
        return health_status