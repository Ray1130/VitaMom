"""
NLP Service for symptom extraction and risk prediction
"""

import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).parent.parent / "symptom_nlp_model"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Label mapping
SYMPTOM_LABELS = [
    "bleeding",
    "dizziness",
    "fever",
    "abdominal_pain",
    "headache",
    "vomiting",
    "swelling",
    "fatigue"
]

class NLPService:
    """Service for NLP operations"""
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern - load model once"""
        if cls._instance is None:
            cls._instance = super(NLPService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize NLP service with trained model"""
        if self._initialized:
            return
        
        try:
            logger.info(f"Loading model from {MODEL_PATH}...")
            
            # Load tokenizer and model
            self.tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
            self.model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
            self.model.to(DEVICE)
            self.model.eval()
            
            logger.info("NLP Service initialized successfully")
            self._initialized = True
            
        except Exception as e:
            logger.error(f"Error initializing NLP Service: {str(e)}")
            raise
    
    def extract_symptoms(self, text: str) -> dict:
        """
        Extract symptoms from text using NLP model
        
        Args:
            text: Input text (SMS message)
            
        Returns:
            dict with:
                - symptoms: dict of symptom labels and confidence scores
                - high_risk_symptoms: list of symptoms with high confidence
                - confidence: overall extraction confidence
                - raw_text: original input
        """
        try:
            if not text or len(text.strip()) == 0:
                return {
                    "symptoms": {label: 0.0 for label in SYMPTOM_LABELS},
                    "high_risk_symptoms": [],
                    "confidence": 0.0,
                    "raw_text": text
                }
            
            # Tokenize input
            inputs = self.tokenizer(
                text,
                padding="max_length",
                truncation=True,
                max_length=128,
                return_tensors="pt"
            )
            
            # Move to device
            input_ids = inputs["input_ids"].to(DEVICE)
            attention_mask = inputs["attention_mask"].to(DEVICE)
            
            # Forward pass
            with torch.no_grad():
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask
                )
            
            # Get probabilities using sigmoid
            logits = outputs.logits[0]
            probabilities = torch.sigmoid(logits).cpu().numpy()
            
            # Create symptom dict
            symptoms = {label: float(prob) for label, prob in zip(SYMPTOM_LABELS, probabilities)}
            
            # High risk symptoms (confidence > 0.5)
            high_risk_symptoms = [
                label for label, prob in symptoms.items() 
                if prob > 0.5
            ]
            
            # Overall confidence (average of high-risk symptom confidence)
            if high_risk_symptoms:
                confidence = np.mean([symptoms[label] for label in high_risk_symptoms])
            else:
                confidence = max(probabilities) if len(probabilities) > 0 else 0.0
            
            return {
                "symptoms": symptoms,
                "high_risk_symptoms": high_risk_symptoms,
                "confidence": float(confidence),
                "raw_text": text
            }
            
        except Exception as e:
            logger.error(f"Error extracting symptoms: {str(e)}")
            raise
    
    def predict_risk_score(self, symptoms: dict, 
                         age: int = None,
                         weeks_pregnant: int = None,
                         previous_complications: bool = False) -> dict:
        """
        Calculate risk score based on symptoms and demographic factors
        
        Args:
            symptoms: dict of symptom labels and confidence scores
            age: Mother's age
            weeks_pregnant: Weeks of pregnancy
            previous_complications: Has previous complications
            
        Returns:
            dict with:
                - risk_score: float (0-1)
                - risk_level: "HIGH", "MEDIUM", "LOW"
                - risk_factors: list of high-risk symptoms
                - explanation: Human readable explanation
        """
        try:
            # Base risk from symptoms
            high_risk_symptom_scores = [score for score in symptoms.values() if score > 0.3]
            
            if not high_risk_symptom_scores:
                base_risk = 0.2
            else:
                # Average of high-risk symptom scores
                base_risk = np.mean(high_risk_symptom_scores)
            
            # Adjust for demographics
            risk_multiplier = 1.0
            risk_factors = []
            
            # Age risk (very young or old pregnancy)
            if age:
                if age < 18 or age > 35:
                    risk_multiplier *= 1.2
                    risk_factors.append(f"Age {age} (risk group)")
            
            # Pregnancy stage risk
            if weeks_pregnant:
                if weeks_pregnant < 12 or weeks_pregnant > 35:
                    risk_multiplier *= 1.15
                    risk_factors.append(f"Pregnancy stage {weeks_pregnant} weeks (higher risk)")
            
            # Previous complications
            if previous_complications:
                risk_multiplier *= 1.25
                risk_factors.append("Previous complications")
            
            # Calculate final risk score
            risk_score = min(base_risk * risk_multiplier, 1.0)
            
            # Determine risk level
            if risk_score >= 0.7:
                risk_level = "HIGH"
            elif risk_score >= 0.4:
                risk_level = "MEDIUM"
            else:
                risk_level = "LOW"
            
            # Get high-risk symptoms
            high_risk_symptoms = [
                label for label, score in symptoms.items() 
                if score > 0.5
            ]
            risk_factors.extend(high_risk_symptoms)
            
            # Create explanation
            if risk_score >= 0.7:
                explanation = f"High risk detected. Symptoms: {', '.join(high_risk_symptoms) if high_risk_symptoms else 'None reported'}. Recommend urgent clinic visit."
            elif risk_score >= 0.4:
                explanation = f"Medium risk. Symptoms: {', '.join(high_risk_symptoms) if high_risk_symptoms else 'None reported'}. Schedule clinic visit soon."
            else:
                explanation = "Low risk. Continue routine antenatal care."
            
            return {
                "risk_score": float(risk_score),
                "risk_level": risk_level,
                "risk_factors": list(set(risk_factors)),  # Remove duplicates
                "explanation": explanation
            }
            
        except Exception as e:
            logger.error(f"Error predicting risk score: {str(e)}")
            raise
    
    def process_symptom_message(self, text: str,
                               age: int = None,
                               weeks_pregnant: int = None,
                               previous_complications: bool = False) -> dict:
        """
        Complete processing pipeline for symptom message
        
        Args:
            text: Input symptom message
            age: Mother's age
            weeks_pregnant: Weeks pregnant
            previous_complications: Previous complications flag
            
        Returns:
            Complete analysis dict with symptoms and risk score
        """
        try:
            # Extract symptoms
            extraction_result = self.extract_symptoms(text)
            
            # Predict risk
            risk_result = self.predict_risk_score(
                symptoms=extraction_result["symptoms"],
                age=age,
                weeks_pregnant=weeks_pregnant,
                previous_complications=previous_complications
            )
            
            # Combine results
            return {
                "input_text": text,
                "symptoms": extraction_result["symptoms"],
                "detected_symptoms": extraction_result["high_risk_symptoms"],
                "extraction_confidence": extraction_result["confidence"],
                "risk_score": risk_result["risk_score"],
                "risk_level": risk_result["risk_level"],
                "risk_factors": risk_result["risk_factors"],
                "explanation": risk_result["explanation"]
            }
            
        except Exception as e:
            logger.error(f"Error in process_symptom_message: {str(e)}")
            raise

# Singleton instance
nlp_service = NLPService()
