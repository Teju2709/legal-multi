# legal-multiagent/models/category_model.py

import torch
from transformers import pipeline
from typing import Dict, List, Any

class DocumentCategoryModel:
    """
    A strong data model for document category classification using a pre-trained
    Transformer model for zero-shot text classification. This model can classify
    documents into predefined categories without requiring a dedicated training dataset.
    """
    
    def __init__(self):
        # List of candidate labels (document categories) for zero-shot classification
        self._candidate_labels: List[str] = [
            'Contracts', 'Property', 'Corporate', 'Family', 'Financial',
            'Litigation', 'Wills & Estate', 'Government'
        ]
        
        # Initialize a zero-shot classification pipeline.
        # This pipeline uses a pre-trained model (like 'facebook/bart-large-mnli' or 'MoritzLaurer/mDeBERTa-v3-base-mnli-xnli')
        # to classify a text into one of the provided labels. It's excellent for handling unseen data.
        try:
            # We'll use a local model for efficiency and to avoid constant API calls.
            # You'll need to download it first using the Hugging Face CLI or an equivalent method.
            self._classifier = pipeline("zero-shot-classification", 
                                       model="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli",
                                       device=0 if torch.cuda.is_available() else -1) # Use GPU if available
            print("Successfully initialized zero-shot classification model.")
        except Exception as e:
            print(f"Error initializing zero-shot classification model: {e}")
            print("Falling back to basic keyword classification.")
            self._classifier = None

    async def classify_text(self, text: str) -> Dict[str, Any]: # type: ignore
        """
        Classifies the given text into one of the predefined categories
        using the zero-shot classification pipeline.

        :param text: The raw text content of the document.
        :return: A dictionary containing the predicted label and its confidence score.
        """
        if not self._classifier:
            # Fallback to a simple keyword-based approach if the model fails to load.
            # Using the existing keyword-based tool as a robust fallback.
            from tools.category_classifier import CategoryClassifierTool
            basic_model = CategoryClassifierTool()
            predicted_category = await basic_model.classify(text)
            return {"label": predicted_category, "score": 0.5}  # Assign a default low score

        # Zero-shot classification
        result = self._classifier(
            text,
            candidate_labels=self._candidate_labels,
            multi_label=False  # We want a single best category
        )
        
        # The result object contains 'labels' and 'scores'
        # e.g., {'labels': ['Contracts', 'Financial'], 'scores': [0.95, 0.04]}
        predicted_label = result['labels'][0]
        confidence_score = result['scores'][0]
        
        return {"label": predicted_label, "score": float(confidence_score)}