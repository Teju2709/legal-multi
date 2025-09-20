import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent

class CorporateAgent(BaseSubAgent):
    """Specialized agent for corporate document analysis"""
    
    def __init__(self):
        subtypes = [
            'Articles of Association (AoA)',
            'Memorandum of Association (MoA)', 
            'Board Resolutions',
            'Share Certificates',
            'Business License',
            'Partnership Deed',
            'Shareholder Agreement',
            'Director Appointment'
        ]
        super().__init__("CorporateAgent", "Corporate", subtypes)
    
    def _initialize_tools(self):
        """Initialize corporate-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for corporate clauses"""
        return {
            'governance': r'board.*?directors|governance.*?structure|management.*?committee|executive.*?powers',
            'shareholding': r'share.*?capital|equity.*?shares|shareholding.*?pattern|voting.*?rights',
            'powers': r'powers.*?directors|authority.*?board|decision.*?making|corporate.*?powers',
            'compliance': r'compliance.*?requirements|statutory.*?obligations|regulatory.*?framework',
            'dividend': r'dividend.*?policy|profit.*?distribution|shareholder.*?returns|dividend.*?declaration',
            'meetings': r'board.*?meeting|shareholder.*?meeting|annual.*?general.*?meeting|quorum',
            'appointment': r'appointment.*?directors|nomination.*?committee|director.*?qualification',
            'audit': r'audit.*?committee|auditor.*?appointment|financial.*?audit|internal.*?audit'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for corporate documents"""
        return {
            'high': [
                'unlimited liability', 'personal guarantee by directors', 'no audit committee',
                'concentrated voting rights', 'no independent directors', 'irregular meetings',
                'non-compliance penalties', 'director disqualification', 'winding up clause'
            ],
            'medium': [
                'related party transactions', 'significant control changes', 'debt covenant breach',
                'material agreements', 'regulatory approval pending', 'minority rights limited',
                'performance guarantees', 'cross default provisions'
            ],
            'low': [
                'independent board', 'audit committee established', 'compliance framework',
                'transparent governance', 'minority protection', 'regular board meetings',
                'proper disclosure norms', 'risk management policy'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for corporate document subtype classification"""
        return {
            'Articles of Association (AoA)': [
                'articles of association', 'articles', 'internal regulations',
                'company constitution', 'corporate governance rules', 'board powers'
            ],
            'Memorandum of Association (MoA)': [
                'memorandum of association', 'memorandum', 'company objects',
                'main objects', 'ancillary objects', 'company formation'
            ],
            'Board Resolutions': [
                'board resolution', 'resolved', 'board meeting', 'directors resolve',
                'board decision', 'corporate resolution', 'board approval'
            ],
            'Share Certificates': [
                'share certificate', 'equity shares', 'share holder', 'certificate number',
                'shares allotted', 'ordinary shares', 'preference shares'
            ],
            'Business License': [
                'business license', 'trade license', 'commercial license',
                'operating permit', 'business registration', 'license renewal'
            ],
            'Partnership Deed': [
                'partnership deed', 'partnership agreement', 'partners', 'partnership firm',
                'profit sharing', 'partner rights', 'partnership business'
            ],
            'Shareholder Agreement': [
                'shareholder agreement', 'shareholders pact', 'investor agreement',
                'equity agreement', 'share purchase agreement', 'subscription agreement'
            ],
            'Director Appointment': [
                'director appointment', 'appointment of director', 'director nomination',
                'board appointment', 'directorship', 'director resignation'
            ]
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify corporate document subtype"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Corporate Document"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate corporate document summary"""
        key_info = []
        
        # Company details
        company_name = self._extract_company_name(text)
        if company_name:
            key_info.append(f"Company: {company_name}")
        
        # Document type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Key parties
        parties = self._extract_corporate_parties(text)
        if parties:
            key_info.append(f"Parties: {', '.join(parties[:2])}")
        
        # Key provisions
        key_provisions = self._extract_key_provisions(text)
        if key_provisions:
            key_info.append(f"Key Provisions: {', '.join(key_provisions[:2])}")
        
        summary = "Corporate Document Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_company_name(self, text: str) -> str:
        """Extract company name from document"""
        company_patterns = [
            r'([A-Z][a-zA-Z\s&]+(?:Limited|Ltd|Private Limited|Pvt Ltd|Corporation|Corp|Inc))',
            r'(?:company|corporation).*?:?\s*([A-Z][a-zA-Z\s&]+)',
            r'(?:M/s|Messrs)\.?\s*([A-Z][a-zA-Z\s&,.-]+)'
        ]
        
        for pattern in company_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return None
    
    def _extract_corporate_parties(self, text: str) -> List[str]:
        """Extract corporate parties (directors, shareholders, etc.)"""
        party_patterns = [
            r'(?:director|shareholder|partner|member).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:Mr|Mrs|Ms|Dr)\.?\s*([A-Z][a-zA-Z\s&,.\-]+).*?(?:director|shareholder)'
        ]
        
        parties = []
        for pattern in party_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            parties.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        return list(dict.fromkeys(parties))[:4]
    
    def _extract_key_provisions(self, text: str) -> List[str]:
        """Extract key corporate provisions"""
        provision_keywords = [
            'authorized capital', 'paid up capital', 'voting rights', 'dividend policy',
            'board composition', 'audit committee', 'compliance officer', 'quorum'
        ]
        
        provisions = []
        text_lower = text.lower()
        
        for keyword in provision_keywords:
            if keyword in text_lower:
                provisions.append(keyword.title())
        
        return provisions[:5]
    
    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key corporate clauses"""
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
        """Assess corporate-specific risks"""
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
        
        # Specific corporate risk analysis
        if 'governance' in clauses:
            for governance_clause in clauses['governance']:
                if 'no independent' in governance_clause.lower():
                    risks['high'].append("Lack of independent directors in governance structure")
        
        if 'compliance' in clauses:
            for compliance_clause in clauses['compliance']:
                if 'penalty' in compliance_clause.lower():
                    risks['medium'].append("Non-compliance penalties mentioned")
        
        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate corporate-specific negotiation points"""
        negotiation_points = []
        
        # Standard corporate negotiation points
        if 'shareholding' in clauses:
            negotiation_points.append("Review shareholding pattern and voting rights distribution")
        
        if 'governance' in clauses:
            negotiation_points.append("Ensure balanced board composition with independent directors")
        
        if 'powers' in clauses:
            negotiation_points.append("Clarify delegation of powers between board and management")
        
        if 'dividend' in clauses:
            negotiation_points.append("Review dividend policy and profit distribution mechanism")
        
        # Risk-based negotiation points
        text_lower = text.lower()
        
        if 'personal guarantee' in text_lower:
            negotiation_points.append("Limit personal guarantee exposure for directors")
        
        if 'unlimited liability' in text_lower:
            negotiation_points.append("Negotiate liability limitations for key stakeholders")
        
        if 'related party' in text_lower:
            negotiation_points.append("Establish clear related party transaction guidelines")
        
        # Default points if none found
        if not negotiation_points:
            negotiation_points = [
                "Establish clear corporate governance framework",
                "Define roles and responsibilities of key officials",
                "Ensure compliance with statutory requirements"
            ]
        
        return negotiation_points[:5]
    
    async def _get_domain_keywords(self) -> List[str]:
        """Get corporate-specific keywords"""
        return [
            'company', 'corporation', 'board', 'directors', 'shareholders',
            'governance', 'compliance', 'resolution', 'shares', 'capital',
            'dividend', 'audit', 'meeting', 'appointment', 'license'
        ]