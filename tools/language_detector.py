import re
import logging
from typing import Dict, List, Tuple
from langdetect import detect, detect_langs, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

# Set seed for consistent results
DetectorFactory.seed = 0

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LanguageDetector:
    """Advanced language detection tool supporting English, Hindi, and Kannada"""
    
    def __init__(self):
        self.supported_languages = {
            'english': ['en'],
            'hindi': ['hi', 'hi-in'],
            'kannada': ['kn', 'kn-in']
        }
        
        # Language-specific character patterns
        self.language_patterns = {
            'hindi': re.compile(r'[\u0900-\u097F]'),  # Devanagari script
            'kannada': re.compile(r'[\u0C80-\u0CFF]'),  # Kannada script
            'english': re.compile(r'[a-zA-Z]')
        }
        
        # Common legal terms in different languages
        self.legal_keywords = {
            'english': [
                'agreement', 'contract', 'party', 'whereas', 'hereby', 'therefore',
                'consideration', 'terms', 'conditions', 'obligations', 'rights',
                'property', 'deed', 'lease', 'mortgage', 'shall', 'party', 'witness'
            ],
            'hindi': [
                'समझौता', 'अनुबंध', 'पक्ष', 'जबकि', 'इसके द्वारा', 'इसलिए',
                'प्रतिफल', 'शर्तें', 'दायित्व', 'अधिकार', 'संपत्ति', 'पट्टा',
                'बंधक', 'गवाह', 'न्यायालय', 'कानून', 'नियम'
            ],
            'kannada': [
                'ಒಪ್ಪಂದ', 'ಪಕ್ಷ', 'ಆದರೆ', 'ಇದರ ಮೂಲಕ', 'ಆದ್ದರಿಂದ',
                'ಪ್ರತಿಫಲ', 'ನಿಯಮಗಳು', 'ಷರತ್ತುಗಳು', 'ಜವಾಬ್ದಾರಿಗಳು',
                'ಹಕ್ಕುಗಳು', 'ಆಸ್ತಿ', 'ದಾಖಲೆ', 'ಸಾಲ', 'ಸಾಕ್ಷಿ'
            ]
        }
    
    async def detect_language(self, text: str) -> str:
        """Detect the primary language of the text
        
        Args:
            text: Input text for language detection
            
        Returns:
            Detected language ('english', 'hindi', 'kannada', or 'mixed')
        """
        try:
            if not text or len(text.strip()) < 10:
                logger.warning("Text too short for reliable language detection")
                return 'english'  # Default fallback
            
            # Clean text for better detection
            cleaned_text = self._clean_text(text)
            
            # Method 1: Character-based detection
            char_scores = self._character_based_detection(cleaned_text)
            
            # Method 2: langdetect library
            langdetect_result = self._langdetect_detection(cleaned_text)
            
            # Method 3: Keyword-based detection
            keyword_scores = self._keyword_based_detection(cleaned_text)
            
            # Combine results with weights
            final_result = self._combine_detection_results(
                char_scores, langdetect_result, keyword_scores
            )
            
            logger.info(f"Language detected: {final_result}")
            return final_result
            
        except Exception as e:
            logger.error(f"Language detection failed: {str(e)}")
            return 'english'  # Default fallback
    
    def _clean_text(self, text: str) -> str:
        """Clean text for better language detection"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove common noise (numbers, special characters for analysis)
        # But keep them in the text for actual processing
        return text
    
    def _character_based_detection(self, text: str) -> Dict[str, float]:
        """Detect language based on character patterns"""
        scores = {'english': 0, 'hindi': 0, 'kannada': 0}
        total_chars = 0
        
        for char in text:
            if char.isspace() or char.isdigit() or char in '.,!?;:':
                continue
                
            total_chars += 1
            
            for lang, pattern in self.language_patterns.items():
                if pattern.search(char):
                    scores[lang] += 1
        
        # Convert to percentages
        if total_chars > 0:
            for lang in scores:
                scores[lang] = scores[lang] / total_chars
        
        return scores
    
    def _langdetect_detection(self, text: str) -> Dict[str, float]:
        """Use langdetect library for detection"""
        scores = {'english': 0, 'hindi': 0, 'kannada': 0}
        
        try:
            detected_langs = detect_langs(text)
            
            for lang_info in detected_langs:
                lang_code = lang_info.lang
                probability = lang_info.prob
                
                # Map language codes to our supported languages
                for our_lang, codes in self.supported_languages.items():
                    if lang_code in codes:
                        scores[our_lang] = max(scores[our_lang], probability)
                        break
                
                # Handle common language codes
                if lang_code == 'en':
                    scores['english'] = max(scores['english'], probability)
                elif lang_code == 'hi':
                    scores['hindi'] = max(scores['hindi'], probability)
                elif lang_code == 'kn':
                    scores['kannada'] = max(scores['kannada'], probability)
        
        except (LangDetectException, Exception) as e:
            logger.warning(f"langdetect failed: {str(e)}")
        
        return scores
    
    def _keyword_based_detection(self, text: str) -> Dict[str, float]:
        """Detect language based on legal keywords"""
        scores = {'english': 0, 'hindi': 0, 'kannada': 0}
        text_lower = text.lower()
        
        for lang, keywords in self.legal_keywords.items():
            keyword_count = 0
            for keyword in keywords:
                if lang == 'english':
                    # Case-insensitive for English
                    keyword_count += text_lower.count(keyword.lower())
                else:
                    # Exact match for non-English
                    keyword_count += text.count(keyword)
            
            # Normalize by number of keywords and text length
            if len(keywords) > 0 and len(text) > 0:
                scores[lang] = keyword_count / (len(keywords) * (len(text) / 1000))
        
        return scores
    
    def _combine_detection_results(
        self, 
        char_scores: Dict[str, float],
        langdetect_scores: Dict[str, float], 
        keyword_scores: Dict[str, float]
    ) -> str:
        """Combine different detection methods"""
        
        # Weights for different methods
        weights = {
            'character': 0.4,
            'langdetect': 0.4,
            'keyword': 0.2
        }
        
        final_scores = {'english': 0, 'hindi': 0, 'kannada': 0}
        
        # Combine weighted scores
        for lang in final_scores.keys():
            final_scores[lang] = (
                char_scores.get(lang, 0) * weights['character'] +
                langdetect_scores.get(lang, 0) * weights['langdetect'] +
                keyword_scores.get(lang, 0) * weights['keyword']
            )
        
        # Find the language with highest score
        max_lang = max(final_scores.keys(), key=lambda k: final_scores[k])
        max_score = final_scores[max_lang]
        
        # Check if it's a mixed language document
        sorted_scores = sorted(final_scores.values(), reverse=True)
        if len(sorted_scores) > 1 and (sorted_scores[0] - sorted_scores[1]) < 0.1:
            # Scores are very close, might be mixed
            languages_above_threshold = [
                lang for lang, score in final_scores.items() 
                if score > 0.2
            ]
            
            if len(languages_above_threshold) > 1:
                return 'mixed'
        
        # Return the dominant language or default
        return max_lang if max_score > 0.1 else 'english'
    
    def detect_mixed_language(self, text: str) -> List[Tuple[str, float]]:
        """Detect multiple languages and their proportions"""
        try:
            char_scores = self._character_based_detection(text)
            
            # Filter languages with significant presence
            significant_languages = [
                (lang, score) for lang, score in char_scores.items() 
                if score > 0.1
            ]
            
            # Sort by score
            significant_languages.sort(key=lambda x: x[1], reverse=True)
            
            return significant_languages
            
        except Exception as e:
            logger.error(f"Mixed language detection failed: {str(e)}")
            return [('english', 1.0)]
    
    def get_language_confidence(self, text: str) -> Dict[str, float]:
        """Get confidence scores for all supported languages"""
        try:
            char_scores = self._character_based_detection(text)
            langdetect_scores = self._langdetect_detection(text)
            keyword_scores = self._keyword_based_detection(text)
            
            # Combine with equal weights for confidence scoring
            confidence_scores = {}
            for lang in self.supported_languages.keys():
                confidence_scores[lang] = (
                    char_scores.get(lang, 0) * 0.4 +
                    langdetect_scores.get(lang, 0) * 0.4 +
                    keyword_scores.get(lang, 0) * 0.2
                )
            
            return confidence_scores
            
        except Exception as e:
            logger.error(f"Confidence calculation failed: {str(e)}")
            return {'english': 1.0, 'hindi': 0.0, 'kannada': 0.0}
    
    def is_supported_language(self, language: str) -> bool:
        """Check if language is supported"""
        return language.lower() in self.supported_languages.keys()
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return list(self.supported_languages.keys())