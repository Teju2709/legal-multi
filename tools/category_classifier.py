# legal-multiagent/tools/category_classifier.py
import re
from typing import Dict, List

class CategoryClassifierTool:
    def __init__(self):
        # A dictionary mapping keywords to document categories.
        self.keywords: Dict[str, List[str]] = {
            'Contracts': [
                'agreement', 'contract', 'nda', 'employment', 'lease', 'loan', 
                'service', 'partnership', 'purchase'
            ],
            'Property': [
                'deed', 'mortgage', 'title', 'lease deed', 'gift deed', 'conveyance'
            ],
            'Corporate': [
                'articles of association', 'memorandum of association', 'bylaws',
                'resolution', 'share certificate', 'business license'
            ],
            'Family': [
                'marriage certificate', 'divorce petition', 'custody agreement',
                'guardianship', 'adoption'
            ],
            'Financial': [
                'promissory note', 'insurance policy', 'investment agreement',
                'tax return', 'power of attorney', 'financial'
            ],
            'Litigation': [
                'writ', 'petition', 'affidavit', 'pleading', 'judgment', 'court order',
                'case'
            ],
            'Wills & Estate': [
                'will', 'last will', 'trust', 'probate', 'succession certificate',
                'testament'
            ],
            'Government': [
                'passport', 'birth certificate', 'death certificate', 'license',
                'permit', 'compliance certificate', 'visa', 'government'
            ]
        }

    async def classify(self, text: str) -> str:
        """
        Predicts the high-level category of a document based on keyword matching.
        :param text: The raw text extracted from the document.
        :return: The predicted category as a string.
        """
        text_lower = text.lower()
        scores: Dict[str, int] = {category: 0 for category in self.keywords}

        for category, keywords in self.keywords.items():
            for keyword in keywords:
                if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                    scores[category] += 1
        
        # Determine the category with the highest score
        if not any(scores.values()):
            return "General" # Fallback category
        
        predicted_category = max(scores, key=scores.get)
        return predicted_category