import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent

class WillsAgent(BaseSubAgent):
    """Specialized agent for wills and estate document analysis"""
    
    def __init__(self):
        subtypes = [
            'Last Will and Testament',
            'Trust Deed',
            'Probate Application',
            'Succession Certificate',
            'Estate Planning Document',
            'Codicil',
            'Living Will',
            'Power of Attorney (Estate)'
        ]
        super().__init__("WillsAgent", "Wills", subtypes)
    
    def _initialize_tools(self):
        """Initialize wills and estate-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for wills and estate clauses"""
        return {
            'testator_details': r'testator|testatrix|will.*?maker|person.*?making.*?will|grantor',
            'beneficiaries': r'beneficiary|beneficiaries|heir|heirs|legatee|devisee|inherit',
            'executor': r'executor|executrix|administrator|personal.*?representative|estate.*?administrator',
            'assets_bequest': r'bequeath|devise|give.*?devise|leave.*?to|asset.*?distribution|property.*?bequest',
            'guardian_appointment': r'guardian.*?appointed|guardian.*?minor|custody.*?children|guardianship',
            'funeral_instructions': r'funeral.*?arrangements|burial.*?instructions|cremation|last.*?rites',
            'residuary_clause': r'residuary.*?estate|remainder.*?estate|rest.*?residue|balance.*?estate',
            'revocation_clause': r'revoke.*?previous|cancel.*?earlier|supersede.*?will|prior.*?will.*?revoked'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for wills and estate documents"""
        return {
            'high': [
                'will contest', 'disputed succession', 'undue influence', 'mental incapacity',
                'forged signature', 'inadequate witnesses', 'no executor appointed',
                'ambiguous provisions', 'illegal bequest', 'forced heirship violation'
            ],
            'medium': [
                'complex trust provisions', 'minor beneficiaries', 'overseas assets',
                'business succession issues', 'tax implications', 'charitable bequests',
                'conditional gifts', 'life estate provisions'
            ],
            'low': [
                'clear beneficiaries', 'proper execution', 'competent executor',
                'witnessed will', 'standard provisions', 'simple asset distribution',
                'tax planning done', 'regular will updates'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for wills and estate document subtype classification"""
        return {
            'Last Will and Testament': [
                'last will', 'testament', 'will and testament', 'final will',
                'testator', 'testatrix', 'bequeath', 'devise', 'executor'
            ],
            'Trust Deed': [
                'trust deed', 'trust', 'trustee', 'settlor', 'beneficiary',
                'trust property', 'trust fund', 'trust agreement', 'irrevocable trust'
            ],
            'Probate Application': [
                'probate', 'probate application', 'grant of probate', 'probate court',
                'estate administration', 'probate proceedings', 'will probate'
            ],
            'Succession Certificate': [
                'succession certificate', 'legal heir', 'succession rights',
                'heir certificate', 'inheritance certificate', 'legal succession'
            ],
            'Estate Planning Document': [
                'estate planning', 'estate plan', 'succession planning',
                'wealth transfer', 'generation planning', 'estate strategy'
            ],
            'Codicil': [
                'codicil', 'amendment to will', 'will modification',
                'supplementary will', 'will addendum', 'will variation'
            ],
            'Living Will': [
                'living will', 'advance directive', 'medical directive',
                'end of life decisions', 'life support decisions', 'medical treatment'
            ],
            'Power of Attorney (Estate)': [
                'power of attorney', 'estate matters', 'property management',
                'financial decisions', 'enduring power', 'durable power'
            ]
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify wills and estate document subtype"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Estate Document"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate wills and estate document summary"""
        key_info = []
        
        # Testator/Grantor
        testator = self._extract_testator_info(text)
        if testator:
            key_info.append(f"Testator: {testator}")
        
        # Document type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Beneficiaries
        beneficiaries = self._extract_beneficiaries(text)
        if beneficiaries:
            key_info.append(f"Beneficiaries: {', '.join(beneficiaries[:2])}")
        
        # Executor
        executor = self._extract_executor(text)
        if executor:
            key_info.append(f"Executor: {executor}")
        
        summary = "Estate Document Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_testator_info(self, text: str) -> str:
        """Extract testator/grantor information"""
        testator_patterns = [
            r'(?:I|testator|testatrix|grantor|settlor).*?([A-Z][a-zA-Z\s&,.\-]+).*?(?:being|aged|residing)',
            r'(?:will.*?of|testament.*?of)\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'([A-Z][a-zA-Z\s&,.\-]+).*?(?:testator|testatrix|making.*?will)'
        ]
        
        for pattern in testator_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return None
    
    def _extract_beneficiaries(self, text: str) -> List[str]:
        """Extract beneficiary information"""
        beneficiary_patterns = [
            r'(?:to|unto|for)\s*([A-Z][a-zA-Z\s&,.\-]+).*?(?:my|being|absolutely)',
            r'(?:beneficiary|heir|legatee).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:son|daughter|wife|husband|child|children).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)'
        ]
        
        beneficiaries = []
        for pattern in beneficiary_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            beneficiaries.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        return list(dict.fromkeys(beneficiaries))[:5]
    
    def _extract_executor(self, text: str) -> str:
        """Extract executor information"""
        executor_patterns = [
            r'(?:executor|executrix|administrator).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:appoint|nominate).*?([A-Z][a-zA-Z\s&,.\-]+).*?(?:executor|executrix)',
            r'([A-Z][a-zA-Z\s&,.\-]+).*?(?:as.*?executor|as.*?executrix)'
        ]
        
        for pattern in executor_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return None
    
    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key clauses from a wills and estate document based on regex patterns"""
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
        """Assess wills and estate-specific risks"""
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
        
        # Specific wills risk analysis
        if 'revocation_clause' in clauses:
            for revocation_clause in clauses['revocation_clause']:
                if 'by marriage' in revocation_clause.lower():
                    risks['high'].append("Will may be revoked by subsequent marriage of testator")
        
        if 'executor' in clauses:
            if not clauses['executor']:
                 risks['high'].append("No executor appointed, which may complicate probate")
            
        if 'beneficiaries' in clauses:
            num_beneficiaries = len(clauses['beneficiaries'])
            if num_beneficiaries > 5:
                risks['medium'].append("Many beneficiaries may increase complexity of asset distribution")

        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate wills and estate-specific negotiation points"""
        negotiation_points = []
        
        # Standard estate negotiation points
        if 'executor' in clauses:
            if 'no executor appointed' in text.lower():
                 negotiation_points.append("Appoint a competent and willing executor or administrator")
        
        if 'beneficiaries' in clauses:
            negotiation_points.append("Clarify the distribution of assets among beneficiaries")
            
        if 'assets_bequest' in clauses:
            negotiation_points.append("Ensure specific bequests are clearly defined and asset values are updated")
            
        if 'guardian_appointment' in clauses:
            negotiation_points.append("Confirm guardianship arrangements for minor children")

        if 'ambiguous provisions' in text.lower():
            negotiation_points.append("Resolve ambiguous provisions to prevent future disputes")
            
        # Default points if none found
        if not negotiation_points:
            negotiation_points = [
                "Recommend a legal review to ensure validity and compliance",
                "Suggest updating the will to reflect current circumstances",
                "Advise on estate tax planning strategies"
            ]
        
        return negotiation_points[:5]

    async def _get_domain_keywords(self) -> List[str]:
        """Get wills and estate-specific keywords"""
        return [
            'will', 'testament', 'estate', 'probate', 'beneficiary', 'executor',
            'trust', 'codicil', 'inheritance', 'assets', 'deceased', 'heir',
            'power of attorney', 'succession', 'guardian'
        ]