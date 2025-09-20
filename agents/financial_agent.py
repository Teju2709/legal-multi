import re
from typing import Dict, List, Any
from agents.base_sub_agent import BaseSubAgent

class FinancialAgent(BaseSubAgent):
    """Specialized agent for financial document analysis"""
    
    def __init__(self):
        subtypes = [
            'Promissory Note',
            'Insurance Policy',
            'Investment Agreement',
            'Loan Agreement', 
            'Bank Guarantee',
            'Financial Power of Attorney',
            'Tax Documents',
            'Investment Portfolio'
        ]
        super().__init__("FinancialAgent", "Financial", subtypes)
    
    def _initialize_tools(self):
        """Initialize financial-specific analysis tools"""
        self.tools = {
            "clause_patterns": self._get_clause_patterns(),
            "risk_indicators": self._get_risk_indicators(),
            "subtype_keywords": self._get_subtype_keywords()
        }
    
    async def _classify_subtype(self, text: str) -> str:
        """Classify financial document subtype"""
        text_lower = text.lower()
        subtype_scores = {}
        
        for subtype, keywords in self.tools["subtype_keywords"].items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            subtype_scores[subtype] = score
        
        if not subtype_scores or max(subtype_scores.values()) == 0:
            return "General Financial Document"
        
        return max(subtype_scores.keys(), key=lambda k: subtype_scores[k])
    
    async def _generate_summary(self, text: str, language: str) -> str:
        """Generate financial document summary"""
        key_info = []
        
        # Financial parties
        parties = self._extract_financial_parties(text)
        if parties:
            key_info.append(f"Parties: {', '.join(parties[:2])}")
        
        # Document type
        subtype = await self._classify_subtype(text)
        key_info.append(f"Type: {subtype}")
        
        # Financial amount
        amount = self._extract_financial_amount(text)
        if amount:
            key_info.append(f"Amount: {amount}")
        
        # Key terms
        terms = self._extract_financial_terms(text)
        if terms:
            key_info.append(f"Terms: {', '.join(terms[:2])}")
        
        summary = "Financial Document Summary: " + "; ".join(key_info)
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def _extract_financial_parties(self, text: str) -> List[str]:
        """Extract financial parties (borrower, lender, insurer, etc.)"""
        party_patterns = [
            r'(?:borrower|lender|insurer|insured|investor|guarantor).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:policy.*?holder|account.*?holder).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)',
            r'(?:bank|financial.*?institution).*?:?\s*([A-Z][a-zA-Z\s&,.\-]+)'
        ]
        
        parties = []
        for pattern in party_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            parties.extend([match.strip() for match in matches if len(match.strip()) > 3])
        
        return list(dict.fromkeys(parties))[:4]
    
    def _extract_financial_amount(self, text: str) -> str:
        """Extract financial amounts from document"""
        amount_patterns = [
            r'(?:amount|sum|principal|loan|investment|premium|guarantee).*?(?:rs|₹|inr)\.?\s*([\d,]+)',
            r'(?:rs|₹|inr)\.?\s*([\d,]+).*?(?:amount|sum|principal|loan)',
            r'sum.*?(?:rs|₹|inr)\.?\s*([\d,]+)'
        ]
        
        for pattern in amount_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return f"₹{matches[0]}"
        
        return None
    
    def _extract_financial_terms(self, text: str) -> List[str]:
        """Extract key financial terms"""
        term_keywords = [
            'interest rate', 'maturity period', 'repayment schedule', 'collateral security',
            'premium amount', 'coverage period', 'investment tenure', 'lock-in period'
        ]
        
        terms = []
        text_lower = text.lower()
        
        for keyword in term_keywords:
            if keyword in text_lower:
                terms.append(keyword.title())
        
        return terms[:5]
    
    async def _extract_clauses(self, text: str) -> Dict[str, List[str]]:
        """Extract key financial clauses"""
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
        """Assess financial-specific risks"""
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
        
        # Specific financial risk analysis
        if 'security' in clauses:
            for security_clause in clauses['security']:
                if 'no security' in security_clause.lower() or 'unsecured' in security_clause.lower():
                    risks['high'].append("Unsecured financial obligation with higher default risk")
        
        if 'interest_rate' in clauses:
            for rate_clause in clauses['interest_rate']:
                if 'variable' in rate_clause.lower() or 'floating' in rate_clause.lower():
                    risks['medium'].append("Variable interest rate creates payment uncertainty")
        
        return risks
    
    async def _generate_negotiation_points(self, text: str, clauses: Dict[str, List[str]]) -> List[str]:
        """Generate financial-specific negotiation points"""
        negotiation_points = []
        
        # Standard financial negotiation points
        if 'interest_rate' in clauses:
            negotiation_points.append("Review interest rate competitiveness and consider fixed vs variable")
        
        if 'repayment' in clauses:
            negotiation_points.append("Negotiate flexible repayment terms aligned with cash flow")
        
        if 'security' in clauses:
            negotiation_points.append("Evaluate security requirements and explore alternatives")
        
        if 'default' in clauses:
            negotiation_points.append("Negotiate reasonable default cure periods and penalties")
        
        # Risk-based negotiation points
        text_lower = text.lower()
        
        if 'personal guarantee' in text_lower:
            negotiation_points.append("Limit personal guarantee exposure and define release conditions")
        
        if 'prepayment' in text_lower:
            negotiation_points.append("Negotiate prepayment options without excessive penalties")
        
        if 'cross default' in text_lower:
            negotiation_points.append("Review cross-default clauses and materiality thresholds")
        
        # Default points if none found
        if not negotiation_points:
            negotiation_points = [
                "Review all financial terms for market competitiveness",
                "Ensure adequate protection against default scenarios",
                "Clarify all fees, charges, and penalty structures"
            ]
        
        return negotiation_points[:5]
    
    async def _get_domain_keywords(self) -> List[str]:
        """Get financial-specific keywords"""
        return [
            'financial', 'loan', 'interest', 'principal', 'repayment', 'investment',
            'insurance', 'premium', 'guarantee', 'security', 'collateral',
            'default', 'maturity', 'amount', 'payment', 'terms'
        ]
    
    def _get_clause_patterns(self) -> Dict[str, str]:
        """Define regex patterns for financial clauses"""
        return {
            'principal_amount': r'principal.*?amount|loan.*?amount|sum.*?(?:rs|₹|inr).*?[\d,]+|principal.*?sum',
            'interest_rate': r'interest.*?rate|rate.*?interest|per.*?annum|annual.*?rate|monthly.*?rate',
            'repayment': r'repayment.*?terms|installment|monthly.*?payment|repayment.*?schedule|emi',
            'security': r'security|collateral|guarantee|pledge|mortgage|hypothecation',
            'default': r'default|breach|non.*?payment|overdue|penalty.*?interest|late.*?payment',
            'maturity': r'maturity.*?date|due.*?date|expiry.*?date|term.*?period|tenure',
            'insurance_coverage': r'coverage.*?amount|sum.*?assured|insurance.*?benefit|policy.*?amount',
            'investment_terms': r'investment.*?period|lock.*?in.*?period|investment.*?amount|portfolio.*?value'
        }
    
    def _get_risk_indicators(self) -> Dict[str, List[str]]:
        """Define risk level indicators for financial documents"""
        return {
            'high': [
                'no collateral security', 'unsecured loan', 'variable interest rate',
                'cross default clause', 'personal guarantee required', 'immediate recall',
                'no grace period', 'compound interest penalty', 'floating rate risk'
            ],
            'medium': [
                'partial security', 'moderate interest rate', 'standard default terms',
                'limited guarantee', 'market linked returns', 'prepayment penalty',
                'currency fluctuation risk', 'credit rating dependent'
            ],
            'low': [
                'fully secured', 'fixed interest rate', 'reasonable repayment terms',
                'grace period provided', 'standard market rates', 'government backing',
                'deposit insurance covered', 'regulatory compliance'
            ]
        }
    
    def _get_subtype_keywords(self) -> Dict[str, List[str]]:
        """Keywords for financial document subtype classification"""
        return {
            'Promissory Note': [
                'promissory note', 'promise to pay', 'promissor', 'promisee',
                'unconditional promise', 'payment promise', 'note payable'
            ],
            'Insurance Policy': [
                'insurance policy', 'policy holder', 'insured', 'insurer',
                'premium', 'sum assured', 'coverage', 'claim', 'beneficiary'
            ],
            'Investment Agreement': [
                'investment agreement', 'investor', 'investment fund', 'portfolio',
                'investment returns', 'capital gains', 'investment period'
            ],
            'Loan Agreement': [
                'loan agreement', 'borrower', 'lender', 'loan amount',
                'interest rate', 'repayment', 'loan terms', 'credit facility'
            ],
            'Bank Guarantee': [
                'bank guarantee', 'guarantee', 'performance guarantee',
                'financial guarantee', 'guarantee amount', 'beneficiary'
            ],
            'Financial Power of Attorney': [
                'power of attorney', 'financial matters', 'banking authority',
                'financial decisions', 'attorney', 'principal', 'agent'
            ],
            'Tax Documents': [
                'tax return', 'income tax', 'tax assessment', 'tax liability',
                'tax deduction', 'tax certificate', 'tds certificate'
            ],
            'Investment Portfolio': [
                'investment portfolio', 'asset allocation', 'portfolio value',
                'investment holdings', 'diversification', 'portfolio management'
            ]
        }