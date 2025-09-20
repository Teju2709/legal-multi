import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent

class PropertyAgent(BaseSubAgent):
    """Specialized agent for property document analysis"""
    
    def __init__(self):
        subtypes = [
            'Sale Deed',
            'Mortgage Agreement',
            'Lease Deed', 
            'Gift Deed',
            'Title Document',
            'Property Registration',
            'Power of Attorney (Property)'
        ]
        super().__init__("PropertyAgent", "Property", subtypes)
    
    def _initialize_tools(self):
        """Initialize property-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for property clauses"""
        return {
            'ownership': r'owner.*?property|title.*?holder|proprietor|absolute.*?ownership',
            'boundaries': r'bound.*?(?:north|south|east|west)|survey.*?number|plot.*?boundaries|dimensions',
            'encumbrances': r'encumbrance|lien|mortgage|charge|burden|restriction',
            'consideration': r'consideration.*?amount|purchase.*?price|sale.*?value|paid.*?sum',
            'registration': r'registration.*?(?:fee|charges|document)|sub.*?registrar|stamp.*?duty',
            'possession': r'possession.*?delivery|vacant.*?possession|physical.*?handover',
            'covenants': r'covenant|undertaking|assurance|guarantee|warranty',
            'easements': r'easement|right.*?way|access.*?rights|passage.*?rights'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for property documents"""
        return {
            'high': [
                'disputed property', 'litigation pending', 'court case',
                'encumbrance certificate not clear', 'unauthorized construction',
                'no clear title', 'possession not delivered', 'mortgaged property'
            ],
            'medium': [
                'pending approvals', 'partial payment', 'shared ownership',
                'leasehold property', 'society approval pending',
                'minor encumbrances', 'easement rights'
            ],
            'low': [
                'clear title', 'freehold property', 'no encumbrances',
                'approved layout', 'possession delivered',
                'all documents verified', 'registered property'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for property document subtype classification"""
        return {
            'Sale Deed': [
                'sale deed', 'conveyance deed', 'purchase', 'buyer', 'seller',
                'sale consideration', 'absolute sale', 'conveyance'
            ],
            'Mortgage Agreement': [
                'mortgage', 'mortgagor', 'mortgagee', 'security', 'loan against property',
                'hypothecation', 'pledge', 'collateral security'
            ],
            'Lease Deed': [
                'lease', 'lessor', 'lessee', 'rental', 'lease period',
                'lease rent', 'tenancy', 'demised premises'
            ],
            'Gift Deed': [
                'gift', 'donor', 'donee', 'gift deed', 'gratuitous transfer',
                'without consideration', 'love and affection'
            ],
            'Title Document': [
                'title', 'title deed', 'ownership document', 'property title',
                'clear title', 'marketable title', 'good title'
            ],
            'Property Registration': [
                'registration', 'sub registrar', 'registered document',
                'registration fee', 'stamp duty', 'registration number'
            ],
            'Power of Attorney (Property)': [
                'power of attorney', 'attorney', 'agent', 'authorize',
                'property matters', 'general power', 'special power'
            ]
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify property document subtype"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Property Document"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate property document summary"""
        key_info = []
        
        # Property details
        property_details = self._extract_property_details(text)
        if property_details:
            key_info.append(f"Property: {property_details}")
        
        # Document type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Parties involved
        parties = self._extract_parties(text)
        if parties:
            key_info.append(f"Parties: {', '.join(parties[:2])}")
        
        # Consideration/Value
        consideration = self._extract_consideration(text)
        if consideration:
            key_info.append(f"Value: {consideration}")
        
        summary = "Property Document Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_property_details(self, text: str) -> str:
        """Extract property location and details"""
        property_patterns = [
            r'(?:plot|house|apartment|land|property).*?(?:no|number)\.?\s*(\d+[A-Za-z0-9\-/]*)',
            r'(?:situated|located|lying).*?(?:at|in)\s*([A-Za-z\s,.-]+?)(?:\.|,|\s*survey)',
            r'survey.*?(?:no|number)\.?\s*(\d+[A-Za-z0-9\-/]*)'
        ]
        
        property_info = []
        for pattern in property_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                property_info.extend(matches[:2])
        
        return ', '.join(property_info[:3]) if property_info else None
    
    def _extract_parties(self, text: str) -> List[str]:
        """Extract party names from property document"""
        party_patterns = [
            r'(?:vendor|seller|lessor|donor|mortgagor).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:purchaser|buyer|lessee|donee|mortgagee).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)'
        ]
        
        parties = []
        for pattern in party_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            parties.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        return list(dict.fromkeys(parties))[:4]  # Remove duplicates, max 4
    
    def _extract_consideration(self, text: str) -> str:
        """Extract consideration amount"""
        consideration_patterns = [
            r'(?:consideration|price|value|amount).*?(?:rs|₹|inr)\.?\s*([\d,]+)',
            r'(?:rs|₹|inr)\.?\s*([\d,]+).*?(?:consideration|price|value)',
            r'sum.*?(?:rs|₹|inr)\.?\s*([\d,]+)'
        ]
        
        for pattern in consideration_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return f"₹{matches[0]}"
        
        return None
    
    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key property clauses"""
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
        """Assess property-specific risks"""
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
        
        # Specific property risk analysis
        if 'encumbrances' in clauses:
            for encumbrance in clauses['encumbrances']:
                if any(word in encumbrance.lower() for word in ['not clear', 'pending', 'disputed']):
                    risks['high'].append("Property has encumbrances or unclear title")
        
        if 'possession' in clauses:
            for possession_clause in clauses['possession']:
                if 'not delivered' in possession_clause.lower():
                    risks['medium'].append("Possession delivery issues mentioned")
        
        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate property-specific negotiation points"""
        negotiation_points = []
        
        # Standard property negotiation points
        if 'consideration' in clauses:
            negotiation_points.append("Review consideration amount and payment schedule")
        
        if 'possession' in clauses:
            negotiation_points.append("Clarify possession delivery timeline and conditions")
        
        if 'registration' in clauses:
            negotiation_points.append("Verify registration fees and stamp duty calculations")
        
        if 'encumbrances' in clauses:
            negotiation_points.append("Ensure clear encumbrance certificate before completion")
        
        # Risk-based negotiation points
        text_lower = text.lower()
        
        if 'pending approval' in text_lower:
            negotiation_points.append("Obtain all pending approvals before transaction")
        
        if 'shared' in text_lower or 'joint' in text_lower:
            negotiation_points.append("Clarify rights and responsibilities of co-owners")
        
        if 'easement' in text_lower:
            negotiation_points.append("Define easement rights and access provisions clearly")
        
        # Default points if none found
        if not negotiation_points:
            negotiation_points = [
                "Verify property title and ownership documents",
                "Confirm property boundaries and survey details",
                "Ensure all statutory compliances are met"
            ]
        
        return negotiation_points[:5]
    
    async def _get_domain_keywords(self) -> List[str]:
        """Get property-specific keywords"""
        return [
            'property', 'land', 'deed', 'title', 'ownership', 'possession',
            'registration', 'sale', 'purchase', 'lease', 'mortgage',
            'boundaries', 'survey', 'encumbrance', 'consideration'
        ]