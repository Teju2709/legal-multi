import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent
import asyncio

class ContractsAgent(BaseSubAgent):
    """Specialized agent for contract document analysis"""
    
    def __init__(self):
        subtypes = [
            'Employment Contract',
            'Rental/Lease Agreement', 
            'Loan Agreement',
            'Service Agreement',
            'Non-Disclosure Agreement (NDA)',
            'Partnership Agreement',
            'Purchase Agreement'
        ]
        super().__init__("ContractsAgent", "Contracts", subtypes)
    
    def _initialize_tools(self):
        """Initialize contract-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for contract clauses"""
        return {
            'termination': r'terminat[ei].*?(?:clause|provision|section)|end.*?agreement|expir[ey].*?contract|cancel.*?agreement',
            'payment': r'payment.*?terms|salary.*?structure|compensation.*?amount|fee.*?schedule|remuneration',
            'liability': r'liability.*?clause|responsible.*?damages|indemnif.*?provision|limitation.*?liability',
            'confidentiality': r'confidential.*?information|non-disclosure|proprietary.*?data|trade.*?secret',
            'duration': r'duration.*?agreement|term.*?contract|period.*?validity|effective.*?period',
            'jurisdiction': r'jurisdiction.*?clause|governing.*?law|dispute.*?resolution|legal.*?venue',
            'force_majeure': r'force.*?majeure|act.*?god|unforeseeable.*?circumstances|natural.*?disaster',
            'intellectual_property': r'intellectual.*?property|copyright.*?ownership|patent.*?rights|trademark.*?usage'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for contracts"""
        return {
            'high': [
                'unlimited liability', 'personal guarantee', 'immediate termination',
                'no notice period', 'penalty clause', 'liquidated damages',
                'exclusive dealing', 'non-compete forever', 'irrevocable'
            ],
            'medium': [
                'penalty for breach', '90 days notice', 'exclusive agreement',
                'confidentiality breach penalty', 'automatic renewal',
                'fixed price contract', 'performance guarantee'
            ],
            'low': [
                'mutual agreement', 'reasonable notice', 'limited liability',
                'dispute mediation', 'fair termination clause', 'market rate pricing'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for contract subtype classification"""
        return {
            'Employment Contract': [
                'employee', 'employer', 'salary', 'job description', 'employment terms',
                'work hours', 'leave policy', 'probation period', 'resignation'
            ],
            'Rental/Lease Agreement': [
                'tenant', 'landlord', 'rent', 'lease period', 'security deposit',
                'maintenance', 'property', 'premises', 'rental agreement'
            ],
            'Loan Agreement': [
                'borrower', 'lender', 'principal amount', 'interest rate', 'repayment',
                'loan terms', 'collateral', 'default', 'credit'
            ],
            'Service Agreement': [
                'service provider', 'client', 'scope of work', 'deliverables',
                'service level', 'performance metrics', 'service terms'
            ],
            'Non-Disclosure Agreement (NDA)': [
                'confidential information', 'non-disclosure', 'proprietary',
                'trade secrets', 'confidentiality', 'disclosure restrictions'
            ],
            'Partnership Agreement': [
                'partners', 'partnership', 'profit sharing', 'business partnership',
                'joint venture', 'partnership terms', 'partner responsibilities'
            ],
            'Purchase Agreement': [
                'buyer', 'seller', 'purchase price', 'goods', 'delivery terms',
                'warranty', 'purchase conditions', 'sale agreement'
            ]
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify contract subtype based on keywords"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Contract"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate contract summary"""
        # Extract key information for summary
        key_info = []
        
        # Party identification
        parties = self._extract_parties(text)
        if parties:
            key_info.append(f"Parties: {', '.join(parties[:3])}")  # Max 3 parties
        
        # Contract type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Duration/Term
        duration = self._extract_duration(text)
        if duration:
            key_info.append(f"Duration: {duration}")
        
        # Key obligations
        obligations = self._extract_key_obligations(text)
        if obligations:
            key_info.append(f"Key Obligations: {', '.join(obligations[:2])}")
        
        summary = "Contract Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_parties(self, text: str) -> List[str]:
        """Extract party names from contract"""
        # Simple regex to find party names - can be improved with NLP
        party_patterns = [
            r'between\s+([A-Z][a-zA-Z\s&,.\-]+?)\s+(?:and|&)',
            r'party.*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:company|corporation|individual|entity).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)'
        ]
        
        parties = []
        for pattern in party_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            parties.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        # Remove duplicates and clean
        unique_parties = []
        for party in parties:
            clean_party = re.sub(r'[^\w\s&,.-]', '', party).strip()
            if clean_party and clean_party not in unique_parties:
                unique_parties.append(clean_party)
        
        return unique_parties[:5]  # Return max 5 parties
    
    def _extract_duration(self, text: str) -> str:
        """Extract contract duration"""
        duration_patterns = [
            r'(?:term|duration|period).*?(\d+\s*(?:year|month|day)s?)',
            r'(\d+\s*(?:year|month|day)s?)\s*(?:term|period|duration)',
            r'effective.*?(\d+\s*(?:year|month|day)s?)'
        ]
        
        for pattern in duration_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        
        return None
    
    def _extract_key_obligations(self, text: str) -> List[str]:
        """Extract key obligations from contract"""
        obligation_keywords = [
            'shall provide', 'responsible for', 'agrees to', 'undertakes to',
            'commits to', 'obligated to', 'required to', 'must'
        ]
        
        obligations = []
        text_sentences = text.split('.')
        
        for sentence in text_sentences[:50]:  # Check first 50 sentences
            for keyword in obligation_keywords:
                if keyword in sentence.lower():
                    clean_sentence = sentence.strip()
                    if len(clean_sentence) > 20 and len(clean_sentence) < 200:
                        obligations.append(clean_sentence[:100] + "...")
                        break
        
        return obligations[:3]  # Return top 3 obligations
    
    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key contract clauses"""
        clauses = {}
        
        for clause_type, pattern in self.tools["clause_patterns"].items():
            matches = re.findall(
                f'.{{0,150}}{pattern}.{{0,150}}',
                text,
                re.IGNORECASE | re.DOTALL
            )
            
            # Clean and limit matches
            clean_matches = []
            for match in matches[:3]:  # Top 3 matches per clause type
                clean_match = re.sub(r'\s+', ' ', match.strip())
                if len(clean_match) > 20:
                    clean_matches.append(clean_match[:200] + "..." if len(clean_match) > 200 else clean_match)
            
            if clean_matches:
                clauses[clause_type] = clean_matches
        
        return clauses
    
    async def _assess_risks(self, text: str, clauses: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Assess contract risks"""
        risks = {'high': [], 'medium': [], 'low': []}
        text_lower = text.lower()
        
        for risk_level, indicators in self.tools["risk_indicators"].items():
            for indicator in indicators:
                if indicator in text_lower:
                    # Find the context around the risk indicator
                    context_match = re.search(
                        f'.{{0,100}}{re.escape(indicator)}.{{0,100}}',
                        text_lower,
                        re.IGNORECASE
                    )
                    
                    if context_match:
                        context = context_match.group(0).strip()
                        risk_description = f"{indicator.title()}: {context[:150]}..."
                        risks[risk_level].append(risk_description)
        
        # Additional risk analysis based on clauses
        if 'termination' in clauses:
            for termination_clause in clauses['termination']:
                if 'immediate' in termination_clause.lower():
                    risks['high'].append("Immediate termination clause without notice period")
        
        if 'liability' in clauses:
            for liability_clause in clauses['liability']:
                if 'unlimited' in liability_clause.lower():
                    risks['high'].append("Unlimited liability exposure")
        
        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate contract negotiation suggestions"""
        negotiation_points = []
        
        # Standard negotiation points based on clause analysis
        if 'payment' in clauses:
            negotiation_points.append("Consider negotiating payment terms and schedule flexibility")
        
        if 'termination' in clauses:
            negotiation_points.append("Review termination clauses for adequate notice period")
        
        if 'liability' in clauses:
            negotiation_points.append("Evaluate liability limitations and mutual indemnification")
        
        if 'confidentiality' in clauses:
            negotiation_points.append("Clarify scope and duration of confidentiality obligations")
        
        # Risk-based negotiation points
        text_lower = text.lower()
        
        if 'penalty' in text_lower:
            negotiation_points.append("Review penalty clauses for reasonableness and reciprocity")
        
        if 'exclusive' in text_lower:
            negotiation_points.append("Consider implications of exclusivity provisions")
        
        if 'automatic renewal' in text_lower:
            negotiation_points.append("Evaluate automatic renewal terms and opt-out provisions")
        
        if 'force majeure' not in text_lower and len(text) > 1000:
            negotiation_points.append("Consider adding force majeure clause for unforeseen circumstances")
        
        # Ensure we have some default points if none were found
        if not negotiation_points:
            negotiation_points = [
                "Review all monetary obligations and payment terms",
                "Clarify termination procedures and notice requirements",
                "Ensure balanced risk allocation between parties"
            ]
        
        return negotiation_points[:5]  # Return max 5 points
    
    async def _get_domain_keywords(self) -> List[str]:
        """Get contract-specific keywords for confidence calculation"""
        return [
            'agreement', 'contract', 'party', 'parties', 'terms', 'conditions',
            'obligations', 'rights', 'responsibilities', 'consideration',
            'performance', 'breach', 'termination', 'liability', 'indemnity'
        ]