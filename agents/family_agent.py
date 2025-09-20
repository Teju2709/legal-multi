import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent

class FamilyAgent(BaseSubAgent):
    """Specialized agent for family law document analysis"""
    
    def __init__(self):
        subtypes = [
            'Marriage Certificate',
            'Divorce Petition/Decree',
            'Child Custody Agreement',
            'Guardianship Document',
            'Adoption Papers',
            'Maintenance Agreement',
            'Family Settlement Deed',
            'Prenuptial Agreement'
        ]
        super().__init__("FamilyAgent", "Family", subtypes)
    
    def _initialize_tools(self):
        """Initialize family law-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for family law clauses"""
        return {
            'custody': r'custody.*?child|child.*?custody|visitation.*?rights|parenting.*?time|joint.*?custody',
            'maintenance': r'maintenance.*?amount|alimony|financial.*?support|spousal.*?support|child.*?support',
            'property_division': r'property.*?division|matrimonial.*?property|asset.*?distribution|marital.*?assets',
            'visitation': r'visitation.*?schedule|access.*?rights|meeting.*?arrangements|contact.*?provisions',
            'guardianship': r'guardian.*?appointed|guardianship.*?rights|minor.*?welfare|guardian.*?duties',
            'marriage_terms': r'marriage.*?solemnized|wedding.*?ceremony|matrimonial.*?alliance|marriage.*?registration',
            'divorce_grounds': r'grounds.*?divorce|irreconcilable.*?differences|mutual.*?consent|cruelty|desertion',
            'adoption_terms': r'adoption.*?order|adoptive.*?parents|biological.*?parents|adoption.*?process'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for family documents"""
        return {
            'high': [
                'contested custody', 'domestic violence', 'child abuse allegations',
                'no maintenance provision', 'restraining order', 'parental alienation',
                'substance abuse issues', 'mental health concerns', 'international custody'
            ],
            'medium': [
                'supervised visitation', 'conditional custody', 'maintenance disputes',
                'property dispute pending', 'custody modification', 'relocation issues',
                'educational decisions', 'medical decisions', 'religious upbringing'
            ],
            'low': [
                'mutual consent', 'joint custody', 'adequate maintenance',
                'clear visitation schedule', 'child welfare priority', 'mediation clause',
                'collaborative parenting', 'regular review mechanism'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for family document subtype classification"""
        return {
            'Marriage Certificate': [
                'marriage certificate', 'marriage registration', 'wedding ceremony',
                'matrimonial alliance', 'husband', 'wife', 'spouse', 'married couple'
            ],
            'Divorce Petition/Decree': [
                'divorce petition', 'divorce decree', 'dissolution of marriage',
                'mutual consent divorce', 'contested divorce', 'divorce proceedings'
            ],
            'Child Custody Agreement': [
                'child custody', 'custody agreement', 'parenting plan', 'custody order',
                'joint custody', 'sole custody', 'visitation rights', 'parenting time'
            ],
            'Guardianship Document': [
                'guardianship', 'guardian appointed', 'legal guardian', 'minor welfare',
                'guardianship order', 'guardian duties', 'ward', 'natural guardian'
            ],
            'Adoption Papers': [
                'adoption', 'adoption order', 'adoptive parents', 'biological parents',
                'adoption process', 'child adoption', 'adoption decree', 'foster care'
            ],
            'Maintenance Agreement': [
                'maintenance', 'alimony', 'spousal support', 'child support',
                'financial support', 'maintenance amount', 'periodic payments'
            ],
            'Family Settlement Deed': [
                'family settlement', 'family arrangement', 'family property',
                'family members', 'family dispute resolution', 'family agreement'
            ],
            'Prenuptial Agreement': [
                'prenuptial agreement', 'premarital agreement', 'ante nuptial',
                'pre marriage contract', 'matrimonial contract', 'marriage settlement'
            ]
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify family document subtype"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Family Document"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate family document summary"""
        key_info = []
        
        # Family members
        family_members = self._extract_family_members(text)
        if family_members:
            key_info.append(f"Parties: {', '.join(family_members[:2])}")
        
        # Document type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Children involved
        children = self._extract_children_info(text)
        if children:
            key_info.append(f"Children: {children}")
        
        # Key provisions
        key_provisions = self._extract_key_family_provisions(text)
        if key_provisions:
            key_info.append(f"Key Terms: {', '.join(key_provisions[:2])}")
        
        summary = "Family Document Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_family_members(self, text: str) -> List[str]:
        """Extract family member names"""
        member_patterns = [
            r'(?:husband|wife|spouse|father|mother|parent).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:Mr|Mrs|Ms|Dr)\.?\s*([A-Z][a-zA-Z\s&,.\-]+).*?(?:husband|wife|spouse)',
            r'(?:petitioner|respondent).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)'
        ]
        
        members = []
        for pattern in member_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            members.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        return list(dict.fromkeys(members))[:4]
    
    def _extract_children_info(self, text: str) -> str:
        """Extract information about children"""
        children_patterns = [
            r'(?:child|children|minor).*?(?:aged|age).*?(\d+)',
            r'(\d+).*?(?:year|years).*?old.*?(?:child|minor)',
            r'(?:son|daughter).*?:?\s*([A-Z][a-zA-Z\s]+)'
        ]
        
        children_info = []
        for pattern in children_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            children_info.extend(matches[:3])
        
        if children_info:
            return ', '.join(children_info[:2])
        
        # Check for general mention of children
        if any(word in text.lower() for word in ['child', 'children', 'minor']):
            return "Children involved"
        
        return None
    
    def _extract_key_family_provisions(self, text: str) -> List[str]:
        """Extract key family-related provisions"""
        provision_keywords = [
            'joint custody', 'sole custody', 'maintenance amount', 'visitation rights',
            'child support', 'property division', 'alimony', 'guardianship'
        ]
        
        provisions = []
        text_lower = text.lower()
        
        for keyword in provision_keywords:
            if keyword in text_lower:
                provisions.append(keyword.title())
        
        return provisions[:5]
    
    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key family law clauses"""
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
        """Assess family law-specific risks"""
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
        
        # Specific family law risk analysis
        if 'custody' in clauses:
            for custody_clause in clauses['custody']:
                if 'contested' in custody_clause.lower():
                    risks['high'].append("Contested custody arrangement may require court intervention")
        
        if 'maintenance' in clauses:
            for maintenance_clause in clauses['maintenance']:
                if 'no provision' in maintenance_clause.lower() or 'nil' in maintenance_clause.lower():
                    risks['medium'].append("Inadequate or no maintenance provision")
        
        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate family law-specific negotiation points"""
        negotiation_points = []
        
        # Standard family law negotiation points
        if 'custody' in clauses:
            negotiation_points.append("Establish clear custody and visitation schedule prioritizing child welfare")
        
        if 'maintenance' in clauses:
            negotiation_points.append("Review maintenance amounts considering financial capacity and needs")
        
        if 'property_division' in clauses:
            negotiation_points.append("Ensure fair and equitable division of matrimonial property")
        
        if 'visitation' in clauses:
            negotiation_points.append("Define flexible visitation arrangements considering children's activities")
        
        # Risk-based negotiation points
        text_lower = text.lower()
        
        if 'domestic violence' in text_lower:
            negotiation_points.append("Include safety provisions and supervised visitation if necessary")
        
        if 'international' in text_lower or 'relocation' in text_lower:
            negotiation_points.append("Address relocation restrictions and international travel permissions")
        
        if 'education' in text_lower:
            negotiation_points.append("Clarify decision-making authority for children's education and healthcare")
        
        # Default points if none found
        if not negotiation_points:
            negotiation_points = [
                "Prioritize best interests of children in all arrangements",
                "Establish clear communication protocols between parties",
                "Include provisions for review and modification of terms"
            ]
        
        return negotiation_points[:5]
    
    async def _get_domain_keywords(self) -> List[str]:
        """Get family law-specific keywords"""
        return [
            'family', 'marriage', 'divorce', 'custody', 'children', 'maintenance',
            'alimony', 'visitation', 'guardianship', 'adoption', 'spouse',
            'husband', 'wife', 'parent', 'child', 'support'
        ]