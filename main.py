#!/usr/bin/env python3
"""
Legal Multi-Agent System
Main entry point for document analysis and routing system
"""

import os
import sys
import logging
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional, List
import argparse
import json
from datetime import datetime

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import agents
from agents.master_agent import MasterAgent
from agents.contracts_agent import ContractsAgent
from agents.property_agent import PropertyAgent
from agents.corporate_agent import CorporateAgent
from agents.family_agent import FamilyAgent
from agents.financial_agent import FinancialAgent
from agents.litigation_agent import LitigationAgent
from agents.wills_agent import WillsAgent
from agents.government_agent import GovernmentAgent

# Import tools
from tools.ocr_tool import OCRTool
from tools.language_detector import LanguageDetector
from tools.category_classifier import CategoryClassifierTool
from tools.router_tool import RouterTool

# Configuration
from config.agent_config import load_config

class LegalMultiAgentSystem:
    """
    Main orchestrator for the legal document analysis system
    """
    
    def __init__(self, config_path: str = "config/agent_config.yaml"):
        """
        Initialize the multi-agent system
        
        Args:
            config_path: Path to configuration file
        """
        self.config = load_config(config_path)
        self.setup_logging()
        self.initialize_agents()
        self.initialize_tools()
        
        # Results storage
        self.analysis_results = {}
        self.session_id = self.generate_session_id()
        
    def setup_logging(self):
        """Setup logging configuration"""
        log_level = self.config.get('logging', {}).get('level', 'INFO')
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        logging.basicConfig(
            level=getattr(logging, log_level),
            format=log_format,
            handlers=[
                logging.FileHandler('logs/legal_agent_system.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Legal Multi-Agent System initialized")
        
    def initialize_agents(self):
        """Initialize all specialist agents"""
        self.logger.info("Initializing specialist agents...")
        
        agent_config = self.config.get('agents', {})
        
        # Initialize master agent
        self.master_agent = MasterAgent(agent_config.get('master', {}))
        
        # Initialize specialist agents
        self.specialist_agents = {
            'contracts': ContractsAgent(agent_config.get('contracts', {})),
            'property': PropertyAgent(agent_config.get('property', {})),
            'corporate': CorporateAgent(agent_config.get('corporate', {})),
            'family': FamilyAgent(agent_config.get('family', {})),
            'financial': FinancialAgent(agent_config.get('financial', {})),
            'litigation': LitigationAgent(agent_config.get('litigation', {})),
            'wills': WillsAgent(agent_config.get('wills', {})),
            'government': GovernmentAgent(agent_config.get('government', {}))
        }
        
        self.logger.info(f"Initialized {len(self.specialist_agents)} specialist agents")
        
    def initialize_tools(self):
        """Initialize all tools"""
        self.logger.info("Initializing tools...")
        
        tools_config = self.config.get('tools', {})
        
        self.tools = {
            'ocr': OCRTool(tools_config.get('ocr', {})),
            'language_detector': LanguageDetector(tools_config.get('language', {})),
            'category_classifier': CategoryClassifier(tools_config.get('classifier', {})),
            'router': RouterTool(tools_config.get('router', {}))
        }
        
        self.logger.info("All tools initialized successfully")
        
    def generate_session_id(self) -> str:
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"legal_analysis_{timestamp}"
        
    async def process_document(self, 
                             file_path: str, 
                             user_query: Optional[str] = None,
                             output_format: str = "json") -> Dict[str, Any]:
        """
        Main document processing pipeline
        
        Args:
            file_path: Path to document file
            user_query: Optional specific user query
            output_format: Output format (json, text, html)
            
        Returns:
            Analysis results dictionary
        """
        self.logger.info(f"Processing document: {file_path}")
        
        try:
            # Step 1: Document validation and preprocessing
            doc_info = await self.validate_and_preprocess(file_path)
            
            # Step 2: Master agent processing
            master_result = await self.master_agent.process(doc_info, user_query)
            
            # Step 3: Route to specialist agent
            specialist_result = await self.route_to_specialist(master_result)
            
            # Step 4: Compile final results
            final_result = self.compile_results(master_result, specialist_result, doc_info)
            
            # Step 5: Format output
            formatted_result = self.format_output(final_result, output_format)
            
            # Step 6: Save results
            await self.save_results(formatted_result, file_path)
            
            self.logger.info("Document processing completed successfully")
            return formatted_result
            
        except Exception as e:
            self.logger.error(f"Error processing document: {str(e)}")
            raise
            
    async def validate_and_preprocess(self, file_path: str) -> Dict[str, Any]:
        """
        Validate document and extract basic information
        
        Args:
            file_path: Path to document
            
        Returns:
            Document information dictionary
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Document not found: {file_path}")
            
        file_extension = Path(file_path).suffix.lower()
        file_size = os.path.getsize(file_path)
        
        # Validate file type
        supported_types = ['.pdf', '.docx', '.doc', '.txt', '.png', '.jpg', '.jpeg']
        if file_extension not in supported_types:
            raise ValueError(f"Unsupported file type: {file_extension}")
            
        # Validate file size (max 50MB)
        max_size = 50 * 1024 * 1024  # 50MB
        if file_size > max_size:
            raise ValueError(f"File too large: {file_size} bytes (max: {max_size})")
            
        return {
            'file_path': file_path,
            'file_name': Path(file_path).name,
            'file_extension': file_extension,
            'file_size': file_size,
            'timestamp': datetime.now().isoformat()
        }
        
    async def route_to_specialist(self, master_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route document to appropriate specialist agent
        
        Args:
            master_result: Results from master agent
            
        Returns:
            Specialist analysis results
        """
        category = master_result.get('category', '').lower()
        
        if category not in self.specialist_agents:
            raise ValueError(f"No specialist agent found for category: {category}")
            
        specialist_agent = self.specialist_agents[category]
        
        self.logger.info(f"Routing to {category} specialist agent")
        
        # Process with specialist agent
        specialist_result = await specialist_agent.analyze(master_result)
        
        return specialist_result
        
    def compile_results(self, 
                       master_result: Dict[str, Any], 
                       specialist_result: Dict[str, Any],
                       doc_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compile all analysis results
        
        Args:
            master_result: Master agent results
            specialist_result: Specialist agent results
            doc_info: Document metadata
            
        Returns:
            Compiled results
        """
        return {
            'session_id': self.session_id,
            'document_info': doc_info,
            'master_analysis': master_result,
            'specialist_analysis': specialist_result,
            'processing_timestamp': datetime.now().isoformat(),
            'system_version': self.config.get('version', '1.0.0')
        }
        
    def format_output(self, results: Dict[str, Any], format_type: str) -> Dict[str, Any]:
        """
        Format results according to specified format
        
        Args:
            results: Raw results dictionary
            format_type: Output format (json, text, html)
            
        Returns:
            Formatted results
        """
        if format_type.lower() == 'json':
            return results
        elif format_type.lower() == 'text':
            return self.format_as_text(results)
        elif format_type.lower() == 'html':
            return self.format_as_html(results)
        else:
            return results
            
    def format_as_text(self, results: Dict[str, Any]) -> str:
        """Format results as plain text"""
        text_output = []
        text_output.append("=" * 60)
        text_output.append("LEGAL DOCUMENT ANALYSIS REPORT")
        text_output.append("=" * 60)
        text_output.append("")
        
        # Document info
        doc_info = results.get('document_info', {})
        text_output.append(f"Document: {doc_info.get('file_name', 'Unknown')}")
        text_output.append(f"Processed: {results.get('processing_timestamp', 'Unknown')}")
        text_output.append("")
        
        # Master analysis
        master = results.get('master_analysis', {})
        text_output.append(f"Language: {master.get('language', 'Unknown')}")
        text_output.append(f"Category: {master.get('category', 'Unknown')}")
        text_output.append("")
        
        # Specialist analysis
        specialist = results.get('specialist_analysis', {})
        if 'summary' in specialist:
            text_output.append("SUMMARY:")
            text_output.append(specialist['summary'])
            text_output.append("")
        
        return "\n".join(text_output)
        
    def format_as_html(self, results: Dict[str, Any]) -> str:
        """Format results as HTML"""
        # Basic HTML template - can be enhanced
        html_template = """
        <html>
        <head>
            <title>Legal Document Analysis</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .header { background: #f0f0f0; padding: 20px; border-radius: 5px; }
                .section { margin: 20px 0; }
                .risk-high { color: red; font-weight: bold; }
                .risk-medium { color: orange; font-weight: bold; }
                .risk-low { color: green; font-weight: bold; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Legal Document Analysis Report</h1>
                <p>Document: {doc_name}</p>
                <p>Processed: {timestamp}</p>
            </div>
            <div class="section">
                <h2>Analysis Results</h2>
                <p>Language: {language}</p>
                <p>Category: {category}</p>
            </div>
        </body>
        </html>
        """
        
        doc_info = results.get('document_info', {})
        master = results.get('master_analysis', {})
        
        return html_template.format(
            doc_name=doc_info.get('file_name', 'Unknown'),
            timestamp=results.get('processing_timestamp', 'Unknown'),
            language=master.get('language', 'Unknown'),
            category=master.get('category', 'Unknown')
        )
        
    async def save_results(self, results: Dict[str, Any], original_file: str):
        """
        Save analysis results to file
        
        Args:
            results: Analysis results
            original_file: Original document path
        """
        # Create results directory
        results_dir = Path("results")
        results_dir.mkdir(exist_ok=True)
        
        # Generate result filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_name = Path(original_file).stem
        result_file = results_dir / f"{original_name}_analysis_{timestamp}.json"
        
        # Save results
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
            
        self.logger.info(f"Results saved to: {result_file}")
        
    async def batch_process(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """
        Process multiple documents in batch
        
        Args:
            file_paths: List of document paths
            
        Returns:
            List of analysis results
        """
        self.logger.info(f"Starting batch processing of {len(file_paths)} documents")
        
        results = []
        for file_path in file_paths:
            try:
                result = await self.process_document(file_path)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Failed to process {file_path}: {str(e)}")
                results.append({
                    'file_path': file_path,
                    'error': str(e),
                    'status': 'failed'
                })
                
        self.logger.info(f"Batch processing completed. {len(results)} results generated")
        return results

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Legal Multi-Agent Document Analysis System')
    parser.add_argument('--file', '-f', type=str, help='Path to document file')
    parser.add_argument('--batch', '-b', type=str, help='Path to directory for batch processing')
    parser.add_argument('--query', '-q', type=str, help='Specific query about the document')
    parser.add_argument('--format', choices=['json', 'text', 'html'], 
                       default='json', help='Output format')
    parser.add_argument('--config', '-c', type=str, 
                       default='config/agent_config.yaml', help='Configuration file path')
    parser.add_argument('--ui', action='store_true', help='Launch Streamlit UI')
    parser.add_argument('--version', action='version', version='Legal Multi-Agent System v1.0.0')
    
    args = parser.parse_args()
    
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    
    if args.ui:
        # Launch Streamlit UI
        import subprocess
        subprocess.run([sys.executable, "-m", "streamlit", "run", "ui/streamlit_app.py"])
        return
    
    # Initialize system
    system = LegalMultiAgentSystem(args.config)
    
    async def run_analysis():
        if args.file:
            # Single file processing
            result = await system.process_document(args.file, args.query, args.format)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
        elif args.batch:
            # Batch processing
            batch_dir = Path(args.batch)
            if not batch_dir.exists():
                print(f"Error: Directory not found: {batch_dir}")
                return
                
            file_paths = []
            for ext in ['*.pdf', '*.docx', '*.doc', '*.txt', '*.png', '*.jpg', '*.jpeg']:
                file_paths.extend(batch_dir.glob(ext))
                
            if not file_paths:
                print(f"No supported files found in: {batch_dir}")
                return
                
            results = await system.batch_process([str(p) for p in file_paths])
            print(json.dumps(results, indent=2, ensure_ascii=False))
            
        else:
            print("Error: Please specify either --file or --batch option")
            parser.print_help()
    
    # Run the analysis
    try:
        asyncio.run(run_analysis())
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()