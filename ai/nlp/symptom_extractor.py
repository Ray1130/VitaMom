"""
NLP Symptom Extractor
Extract symptoms from unstructured text (SMS/IVR messages)
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)

class SymptomExtractor:
    """Extract symptoms from Vietnamese/English text"""
    
    def __init__(self, symptom_dict_path: str = "ai/nlp/symptom_dict.json"):
        """Load symptom dictionary"""
        try:
            with open(symptom_dict_path, 'r', encoding='utf-8') as f:
                self.symptom_dict = json.load(f)
            logger.info("Symptom dictionary loaded")
        except Exception as e:
            logger.error(f"Error loading symptom dictionary: {str(e)}")
            self.symptom_dict = {"english": {}, "vietnamese": {}}
    
    def extract_symptoms(self, text: str) -> Dict[str, int]:
        """
        Extract symptoms from text
        
        Args:
            text: SMS or IVR message in English or Vietnamese
        
        Returns:
            Dictionary with symptom flags:
            {
                'bleeding': 0/1,
                'dizziness': 0/1,
                'fever': 0/1,
                'pain': 0/1,
                ...
            }
        """
        text = text.lower().strip()
        
        # Initialize all symptoms to 0
        symptoms = {symptom: 0 for symptom_list in self.symptom_dict.values() 
                    for symptom in symptom_list.keys()}
        
        # Check each language's symptom keywords
        for language, symptom_keywords in self.symptom_dict.items():
            for symptom, keywords in symptom_keywords.items():
                for keyword in keywords:
                    if keyword.lower() in text:
                        symptoms[symptom] = 1
                        logger.info(f"Found symptom: {symptom} (keyword: {keyword})")
                        break
        
        return symptoms
    
    def extract_with_confidence(self, text: str) -> Tuple[Dict[str, int], float]:
        """
        Extract symptoms with confidence score
        
        Returns:
            (symptoms_dict, confidence_score)
        """
        symptoms = self.extract_symptoms(text)
        
        # Count detected symptoms
        detected_count = sum(symptoms.values())
        
        # Confidence based on how many symptoms detected
        # More symptoms = higher confidence in extraction
        if detected_count == 0:
            confidence = 0.3  # Low confidence - no symptoms found
        elif detected_count == 1:
            confidence = 0.7
        else:
            confidence = 0.95
        
        return symptoms, confidence
    
    def get_symptoms_vector(self, text: str) -> List[int]:
        """
        Get ordered symptom vector for ML model
        Order: bleeding, dizziness, fever, pain
        
        Returns:
            [bleeding, dizziness, fever, pain]
        """
        symptoms = self.extract_symptoms(text)
        
        # Return in fixed order for model consistency
        return [
            symptoms.get('bleeding', 0),
            symptoms.get('dizziness', 0),
            symptoms.get('fever', 0),
            symptoms.get('pain', 0)
        ]
    
    def explain_extraction(self, text: str) -> str:
        """Generate explanation of extraction process"""
        symptoms, confidence = self.extract_with_confidence(text)
        
        detected = [s for s, v in symptoms.items() if v == 1]
        
        explanation = f"""
Symptom Extraction Analysis:
- Input: "{text}"
- Confidence: {confidence:.2%}
- Detected symptoms: {', '.join(detected) if detected else 'None'}
        """
        return explanation.strip()

# Example usage (for testing)
if __name__ == "__main__":
    extractor = SymptomExtractor()
    
    test_messages = [
        "Tôi bị chóng mặt và ra máu",
        "I'm dizzy and bleeding",
        "Đau đầu sốt cao"
    ]
    
    for msg in test_messages:
        symptoms, confidence = extractor.extract_with_confidence(msg)
        print(f"\nMessage: {msg}")
        print(f"Symptoms: {symptoms}")
        print(f"Confidence: {confidence:.2%}")
        print(f"Vector: {extractor.get_symptoms_vector(msg)}")
