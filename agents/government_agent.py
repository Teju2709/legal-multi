import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent

class GovernmentAgent(BaseSubAgent):
    """Specialized agent for government and compliance document analysis"""
    
    def __init__(self):
        subtypes = [
            'Passport',
            'Birth/Death Certificate',
            'Driver\'s License',
            'Permit',
            'Compliance Certificate',
            'Visa Document',
            'Tax Document',
            'Property Deed/Title'
        ]
        super().__init__("GovernmentAgent", "Government", subtypes)
    
    def _initialize_tools(self):
        """Initialize government-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for government document clauses"""
        return {
            'personal_details': r'name|full name|date of birth|dob|address|father\'s name|mother\'s name',
            'document_id': r'document number|certificate number|passport number|license number|id number|unique identification',
            'issuing_authority': r'issued by|issuing authority|government of|ministry of|department of|consulate general',
            'validity_period': r'valid until|expiry date|date of issue|date of validity|period of validity',
            'conditions_restrictions': r'conditions|restrictions|not valid for|subject to|endorsement',
            'purpose_of_document': r'purpose|for the purpose of|used for|valid for travel|to be used as proof',
            'signatures_stamps': r'signature of|official stamp|seal of|attestation|duly signed'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for government documents"""
        return {
            'high': [
                'expired', 'invalid', 'forged', 'fake', 'revoked', 'cancelled',
                'material discrepancy', 'misrepresentation of facts', 'fraudulent activity',
                'criminal record'
            ],
            'medium': [
                'approaching expiry', 'renewal required', 'incomplete application',
                'mismatch in details', 'pending verification', 'additional documents required',
                'subject to audit', 'conditional approval'
            ],
            'low': [
                'duly issued', 'verified and approved', 'clear record', 'standard procedure',
                'routine renewal', 'minor clerical error', 'in order'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for government document subtype classification"""
        return {
            'Passport': [
                'passport', 'passport number', 'embassy', 'visa', 'nationality', 'place of issue',
                'date of expiry', 'bio-data page', 'travel document'
            ],
            'Birth/Death Certificate': [
                'birth certificate', 'death certificate', 'date of birth', 'date of death',
                'registrar of births', 'municipal corporation', 'place of birth', 'cause of death'
            ],
            'Driver\'s License': [
                'driver\'s license', 'driving licence', 'rto', 'motor vehicles act',
                'license number', 'vehicle class', 'endorsement', 'validity'
            ],
            'Permit': [
                'permit', 'special permit', 'entry permit', 'work permit', 'construction permit',
                'authorization', 'granted permission', 'license to operate'
            ],
            'Compliance Certificate': [
                'compliance certificate', 'certificate of compliance', 'compliance report',
                'regulatory compliance', 'audit report', 'safety certificate', 'fire safety'
            ],
            'Visa Document': [
                'visa', 'visa stamp', 'visa application', 'consulate', 'immigration',
                'entry visa', 'student visa', 'work visa'
            ],
            'Tax Document': [
                'tax document', 'pan card', 'permanent account number', 'income tax return',
                'tax assessment order', 'income certificate', 'form 16'
            ],
            'Property Deed/Title': [
                'property deed', 'title deed', 'sale deed', 'property ownership',
                'sub-registrar office', 'land record', 'khata'
            ]
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify government document subtype"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Government Document"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate government document summary"""
        key_info = []
        
        # Document Type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Personal Details
        personal_info = self._extract_personal_details(text)
        if personal_info:
            key_info.append(f"Name: {personal_info.get('name', 'N/A')}")
            key_info.append(f"DOB: {personal_info.get('dob', 'N/A')}")
        
        # Document ID
        doc_id = self._extract_document_id(text)
        if doc_id:
            key_info.append(f"Document ID: {doc_id}")
            
        # Issuing Authority
        authority = self._extract_issuing_authority(text)
        if authority:
            key_info.append(f"Issuing Authority: {authority}")
        
        summary = "Government Document Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_personal_details(self, text: str) -> Dict[str, str]:
        """Extract personal details from the document"""
        details = {}
        text_lower = text.lower()
        
        name_match = re.search(r'(?:full name|name of holder|applicant\'s name):\s*([A-Z][a-zA-Z\s,.\-]+)', text, re.IGNORECASE)
        if name_match:
            details['name'] = name_match.group(1).strip()
            
        dob_match = re.search(r'(?:date of birth|dob):\s*(\d{1,2}[/-]\d{1,2}[/-]\d{4})', text_lower)
        if dob_match:
            details['dob'] = dob_match.group(1).strip()
            
        return details
    
    def _extract_document_id(self, text: str) -> str:
        """Extract document number or ID"""
        id_patterns = [
            r'(?:passport no|license no|certificate no|document no)\.?\s*:\s*([A-Z0-9]+)',
            r'(?:number|id no)\.?\s*([A-Z0-9]{8,12})',
            r'(?:pan card no|pan number):\s*([A-Z]{5}[0-9]{4}[A-Z]{1})'
        ]
        
        for pattern in id_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return None
        
    def _extract_issuing_authority(self, text: str) -> str:
        """Extract the issuing government body"""
        authority_patterns = [
            r'(?:issued by|issuing authority|government of)\s*(.*?)(?:,|$|\n)',
            r'(?:ministry|department|bureau|authority)\s*([A-Za-z\s]+)',
            r'(?:consulate general|embassy of)\s*([A-Za-z\s]+)'
        ]
        
        for pattern in authority_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return None

    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key clauses from a government document based on regex patterns"""
        clauses = {}
        
        for clause_type, pattern in self.tools["clause_patterns"].items():
            matches = re.findall(
                f'.{{0,200}}{pattern}.{{0,200}}',
                text,
                re.IGNORECASE | re.DOTALL
            )
            
            clean_matches = []
            for match in matches[:3]:
                clean_match = re.sub(r'\s+', ' ', match.strip())
                if len(clean_match) > 30:
                    clean_matches.append(clean_match[:250] + "..." if len(clean_match) > 250 else clean_match)
            
            if clean_matches:
                clauses[clause_type] = clean_matches
        
        return clauses
    
    async def _assess_risks(self, text: str, clauses: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Assess government document-specific risks"""
        risks = {'high': [], 'medium': [], 'low': []}
        text_lower = text.lower()
        
        for risk_level, indicators in self.tools["risk_indicators"].items():
            for indicator in indicators:
                if indicator in text_lower:
                    context_match = re.search(
                        f'.{{0,100}}{re.escape(indicator)}.{{0,100}}',
                        text_lower
                    )
                    
                    if context_match:
                        context = context_match.group(0).strip()
                        risk_description = f"{indicator.title()}: {context[:150]}..."
                        risks[risk_level].append(risk_description)
        
        # Specific government document risk analysis
        if 'validity_period' in clauses:
            for validity_clause in clauses['validity_period']:
                if 'expired' in validity_clause.lower() or 'not valid' in validity_clause.lower():
                    risks['high'].append("Document is expired or invalid")
                elif 'approaching expiry' in validity_clause.lower() or 'renewal' in validity_clause.lower():
                    risks['medium'].append("Document is nearing its expiry date and requires renewal")

        if 'discrepancy' in text_lower or 'mismatch' in text_lower:
            risks['high'].append("Discrepancy in information which may lead to legal issues")
        
        if 'pending' in text_lower:
            risks['medium'].append("Application or document has pending verification steps")
            
        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate government-specific action points"""
        action_points = []
        
        # Standard government document action points
        if 'validity_period' in clauses:
            action_points.append("Check the document's validity and renewal date.")
        
        if 'personal_details' in clauses:
            action_points.append("Verify all personal details for accuracy and consistency.")
            
        if 'conditions_restrictions' in clauses:
            action_points.append("Review any conditions or restrictions on the document's use.")
        
        # Risk-based action points
        risks = await self._assess_risks(text, clauses)
        if risks['high']:
            action_points.append("Take immediate action to address high-risk issues like document invalidity or forgery.")
        
        if risks['medium']:
            action_points.append("Follow up on any pending verifications or required additional documentation.")
        
        # Default points if none found
        if not action_points:
            action_points = [
                "Ensure all required supporting documents are in place.",
                "Review document for compliance with local laws and regulations.",
                "Consult with a specialist for complex cases or legal advice."
            ]
        
        return action_points[:5]

    async def _get_domain_keywords(self) -> List[str]:
        """Get government-specific keywords"""
        return [
            'passport', 'license', 'certificate', 'permit', 'government', 'compliance',
            'authority', 'ministry', 'department', 'visa', 'document', 'official'
        ]

# This video provides information on changes to Indian passport rules, which is a relevant topic for a `GovernmentAgent` focusing on passports and certificates. Passport Rules Updates: From Mandatory Birth Certificates To Color-Coding, 5 Key Changes Explained
# http://googleusercontent.com/youtube_content/0