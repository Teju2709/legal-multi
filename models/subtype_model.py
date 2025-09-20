# legal-multiagent/models/subtype_model.py

import torch
from transformers import pipeline
from typing import Dict, List, Any

class DocumentSubtypeModel:
    """
    A strong data model for document subtype classification. It leverages a
    pre-trained Transformer model to perform zero-shot classification on legal documents.
    This model can classify documents into specific types like 'Sale Deed' or 'Lease Agreement'
    based on the content, even for subtypes it hasn't been explicitly trained on.
    """
    
    def __init__(self):
        # Define the candidate labels for each major category.
        # This structure allows the subtype classifier to be more precise
        # by only considering labels relevant to the main category.
        self._candidate_labels: Dict[str, List[str]] = {
            'Contracts': [
                'Employment Agreement', 'Rental/Lease Agreement', 'Loan Agreement',
                'Service Agreement', 'Non-Disclosure Agreement (NDA)',
                'Partnership Agreement', 'Purchase Agreement'
            ],
            'Property': [
                'Sale Deed', 'Mortgage Agreement', 'Lease Deed', 'Gift Deed',
                'Title Document', 'Property Registration', 'Power of Attorney (Property)'
            ],
            'Corporate': [
                'Articles of Association (AoA)', 'Memorandum of Association (MoA)',
                'Bylaws', 'Board Resolution', 'Business License', 'Share Certificate'
            ],
            'Family': [
                'Marriage Agreement', 'Divorce Petition', 'Custody Agreement',
                'Guardianship Document', 'Adoption Deed'
            ],
            'Financial': [
                'Promissory Note', 'Insurance Policy', 'Investment Agreement',
                'Tax Return', 'Power of Attorney (Financial)'
            ],
            'Litigation': [
                'Writ Petition', 'Pleadings', 'Affidavit', 'Judgment', 'Settlement Agreement'
            ],
            'Wills & Estate': [
                'Last Will and Testament', 'Trust Deed', 'Probate Document',
                'Succession Certificate'
            ],
            'Government': [
                'Passport', 'Birth Certificate', 'Death Certificate', 'Driver\'s License',
                'Permit', 'Compliance Certificate', 'Visa'
            ]
        }
        
        # Initialize a zero-shot classification pipeline using a robust model.
        try:
            # The 'MoritzLaurer/mDeBERTa-v3-base-mnli-xnli' model is excellent for zero-shot classification
            # in multiple languages and domains.
            self._classifier = pipeline("zero-shot-classification", 
                                       model="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli",
                                       device=0 if torch.cuda.is_available() else -1) # Use GPU if available
            print("Subtype classification model initialized successfully.")
        except Exception as e:
            print(f"Error initializing subtype classification model: {e}")
            self._classifier = None

    async def classify_subtype(self, text: str, category: str) -> Dict[str, Any]:
        """
        Classifies the document into a specific subtype based on its main category.
        
        :param text: The raw text of the document.
        :param category: The main category of the document (e.g., 'Contracts', 'Property').
        :return: A dictionary containing the predicted subtype and its confidence score.
        """
        if not self._classifier:
            return {"label": "Unknown Subtype", "score": 0.0}
            
        # Get the specific candidate labels for the given category.
        # This makes the classification task more focused and accurate.
        candidate_labels = self._candidate_labels.get(category, [])
        if not candidate_labels:
            return {"label": "Unknown Subtype", "score": 0.0}

        # Perform zero-shot classification
        result = self._classifier(
            text,
            candidate_labels=candidate_labels,
            multi_label=False
        )
        
        predicted_label = result['labels'][0]
        confidence_score = result['scores'][0]
        
        return {"label": predicted_label, "score": float(confidence_score)}