import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent

class LitigationAgent(BaseSubAgent):
    """Specialized agent for litigation document analysis"""
    
    def __init__(self):
        subtypes = [
            'Civil Suit/Petition',
            'Criminal Complaint',
            'Writ Petition',
            'Appeal Document',
            'Affidavit',
            'Court Order/Judgment',
            'Bail Application',
            'Arbitration Notice'
        ]
        super().__init__("LitigationAgent", "Litigation", subtypes)
    
    def _initialize_tools(self):
        """Initialize litigation-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for litigation clauses"""
        return {
            'relief_sought': r'relief.*?sought|prayer|wherefore.*?plaintiff|relief.*?claimed|remedy.*?sought',
            'cause_of_action': r'cause.*?action|basis.*?suit|ground.*?complaint|reason.*?litigation',
            'damages': r'damages.*?claimed|compensation.*?sought|monetary.*?relief|pecuniary.*?loss',
            'jurisdiction': r'jurisdiction.*?court|territorial.*?jurisdiction|subject.*?matter.*?jurisdiction',
            'limitation': r'limitation.*?period|time.*?barred|statutory.*?limitation|prescription',
            'interim_relief': r'interim.*?relief|temporary.*?injunction|status.*?quo|ad.*?interim',
            'evidence': r'evidence.*?produced|documentary.*?evidence|witness.*?statement|proof.*?submitted',
            'court_direction': r'court.*?direction|order.*?court|judgment.*?decree|judicial.*?direction'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for litigation documents"""
        return {
            'high': [
                'criminal charges', 'arrest warrant', 'imprisonment', 'heavy penalties',
                'asset attachment', 'business closure', 'license cancellation',
                'contempt of court', 'perjury charges', 'fraud allegations'
            ],
            'medium': [
                'civil damages', 'injunction sought', 'stay application', 'appeal pending',
                'cross examination', 'discovery process', 'mediation ordered',
                'costs imposed', 'surety required', 'conditional relief'
            ],
            'low': [
                'settlement discussions', 'amicable resolution', 'consent terms',
                'agreed facts', 'procedural compliance', 'routine hearing',
                'administrative relief', 'documentation issue'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for litigation document subtype classification"""
        return {
            'Civil Suit/Petition': [
                'civil suit', 'civil petition', 'plaint', 'plaintiff', 'defendant',
                'civil court', 'money suit', 'specific performance', 'declaration suit'
            ],
            'Criminal Complaint': [
                'criminal complaint', 'fir', 'police complaint', 'criminal case',
                'accused', 'complainant', 'criminal court', 'cognizable offence'
            ],
            'Writ Petition': [
                'writ petition', 'mandamus', 'certiorari', 'prohibition', 'habeas corpus',
                'constitutional remedy', 'high court', 'supreme court', 'fundamental rights'
            ],
            'Appeal Document': [
                'appeal', 'appellant', 'respondent', 'appellate court', 'revision',
                'appeal memorandum', 'grounds of appeal', 'appellate jurisdiction'
            ],
            'Affidavit': [
                'affidavit', 'sworn statement', 'deponent', 'solemnly affirm',
                'oath', 'verification', 'true to my knowledge', 'oath commissioner'
            ],
            'Court Order/Judgment': [
                'court order', 'judgment', 'decree', 'judicial order', 'court direction',
                'pronounced', 'delivered', 'operative portion', 'court ruling'
            ],
            'Bail Application': [
                'bail application', 'bail petition', 'anticipatory bail', 'surety',
                'bail bond', 'custody', 'judicial custody', 'bail conditions'
            ],
            'Arbitration Notice': [
                'arbitration', 'arbitrator', 'arbitral tribunal', 'arbitration clause',
                'dispute resolution', 'arbitration proceedings', 'arbitral award'
            ]
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify litigation document subtype"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Litigation Document"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate litigation document summary"""
        key_info = []
        
        # Case parties
        parties = self._extract_litigation_parties(text)
        if parties:
            key_info.append(f"Parties: {', '.join(parties[:2])}")
        
        # Document type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Court/Forum
        court = self._extract_court_info(text)
        if court:
            key_info.append(f"Court: {court}")
        
        # Case number
        case_number = self._extract_case_number(text)
        if case_number:
            key_info.append(f"Case No: {case_number}")
        
        summary = "Litigation Document Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_litigation_parties(self, text: str) -> List[str]:
        """Extract litigation parties"""
        party_patterns = [
            r'(?:plaintiff|petitioner|appellant|complainant).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:defendant|respondent|accused).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:vs|v/s|versus)\.?\s*([A-Z][a-zA-Z\s&,.\-]+)'
        ]
        
        parties = []
        for pattern in party_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            parties.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        return list(dict.fromkeys(parties))[:4]
    
    def _extract_court_info(self, text: str) -> str:
        """Extract court information"""
        court_patterns = [
            r'(?:in.*?the|before.*?the)?\s*(high.*?court|supreme.*?court|district.*?court|sessions.*?court)',
            r'(?:court.*?of|tribunal.*?of)\s*([A-Za-z\s]+)',
            r'(?:honorable|hon\'ble)\s*(.*?court)'
        ]
        
        for pattern in court_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0].strip()
        
        return None
    
    def _extract_case_number(self, text: str) -> str:
        """Extract case number"""
        case_patterns = [
            r'(?:case.*?no|suit.*?no|petition.*?no|criminal.*?case)\.?\s*:?\s*([A-Z0-9\/\-]+)',
            r'(?:no|number)\.?\s*([A-Z0-9\/\-]+).*?(?:of|\/)\s*(\d{4})'
        ]
        
        for pattern in case_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0] if isinstance(matches[0], str) else '/'.join(matches[0])
        
        return None
    
    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key litigation clauses"""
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
        """Assess litigation-specific risks"""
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
        
        # Specific litigation risk analysis
        if 'damages' in clauses:
            for damage_clause in clauses['damages']:
                if any(word in damage_clause.lower() for word in ['heavy', 'substantial', 'punitive']):
                    risks['high'].append("Substantial monetary damages claimed")
        
        if 'limitation' in clauses:
            for limitation_clause in clauses['limitation']:
                if 'time barred' in limitation_clause.lower():
                    risks['high'].append("Case may be time-barred by limitation")
        
        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate litigation-specific negotiation points"""
        negotiation_points = []
        
        # Standard litigation negotiation points
        if 'relief_sought' in clauses:
            negotiation_points.append("Evaluate feasibility and scope of relief sought")
        
        if 'damages' in clauses:
            negotiation_points.append("Assess damage claims and explore settlement options")
        
        if 'interim_relief' in clauses:
            negotiation_points.append("Consider implications of interim relief on business operations")
        
        if 'jurisdiction' in clauses:
            negotiation_points.append("Verify jurisdictional issues and forum selection")
        
        # Risk-based negotiation points
        text_lower = text.lower()
        
        if 'criminal' in text_lower:
            negotiation_points.append("Engage criminal law specialist and consider plea options")
        
        if 'injunction' in text_lower:
            negotiation_points.append("Evaluate impact of injunctive relief and seek modifications")
        
        if 'contempt' in text_lower:
            negotiation_points.append("Ensure strict compliance with court orders to avoid contempt")
        
        # Default points if none found
        if not negotiation_points:
            negotiation_points = [
                "Explore alternative dispute resolution mechanisms",
                "Assess strength of legal position and evidence",
                "Consider cost-benefit analysis of litigation vs settlement"
            ]
        
        return negotiation_points[:5]
    
    async def _get_domain_keywords(self) -> List[str]:
        """Get litigation-specific keywords"""
        return [
            'litigation', 'court', 'lawsuit', 'petition', 'plaintiff', 'defendant',
            'judgment', 'order', 'relief', 'damages', 'evidence', 'hearing',
            'appeal', 'jurisdiction', 'affidavit', 'legal', 'judicial'
        ]