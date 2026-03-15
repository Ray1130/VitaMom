"""
Risk Service
Handles risk prediction using trained ML model with SHAP explainability
"""

import pickle
import logging
import numpy as np
from typing import List, Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class RiskService:
    """
    Risk prediction service using Gradient Boosting with SHAP explainability
    
    Attributes:
        model: Trained GB classifier
        scaler: Feature scaler
        explainer: SHAP explainer instance
        feature_names: List of feature names
    """
    
    # Risk level thresholds
    RISK_THRESHOLDS = {
        'CRITICAL': 0.85,
        'HIGH': 0.7,
        'MEDIUM': 0.5,
        'LOW': 0.0
    }
    
    # Feature names from training
    FEATURE_NAMES = [
        'bleeding', 'dizziness', 'fever', 'abdominal_pain',
        'headache', 'vomiting', 'swelling', 'fatigue'
    ]
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern - load model once"""
        if cls._instance is None:
            cls._instance = super(RiskService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize risk service with trained model"""
        if self._initialized:
            return
        
        self.model = None
        self.scaler = None
        self.explainer = None
        self.feature_names = self.FEATURE_NAMES
        
        self._load_model()
        self._initialized = True
    
    def _load_model(self) -> None:
        """Load model, scaler, and explainer from disk"""
        try:
            model_dir = Path(__file__).parent.parent / "model"
            
            model_path = model_dir / "risk_model.pkl"
            scaler_path = model_dir / "risk_scaler.pkl"
            config_path = model_dir / "risk_model_config.pkl"
            
            if not model_path.exists():
                logger.warning(f"Risk model not found at {model_path}")
                logger.info("Run 'python train_risk_model.py' to train the model")
                return
            
            # Load model
            with open(model_path, 'rb') as f:
                self.model = pickle.load(f)
            logger.info("✓ Risk model loaded")
            
            # Load scaler
            with open(scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
            logger.info("✓ Scaler loaded")
            
            # Load explainer
            try:
                from ai.explain.shap_explainer import ShapExplainer
                self.explainer = ShapExplainer.load_explainer(
                    str(model_path),
                    str(scaler_path),
                    str(config_path)
                )
                logger.info("✓ SHAP explainer loaded")
            except Exception as e:
                logger.warning(f"Could not load SHAP explainer: {str(e)}")
                self.explainer = None
            
        except Exception as e:
            logger.error(f"Error loading risk model: {str(e)}")
    
    def predict_risk(
        self,
        bleeding: int = 0,
        dizziness: int = 0,
        fever: int = 0,
        abdominal_pain: int = 0,
        headache: int = 0,
        vomiting: int = 0,
        swelling: int = 0,
        fatigue: int = 0
    ) -> Dict[str, Any]:
        """
        Predict pregnancy risk from symptoms
        
        Args:
            bleeding: Vaginal bleeding (0/1)
            dizziness: Dizziness/lightheadedness (0/1)
            fever: Fever/high temperature (0/1)
            abdominal_pain: Abdominal pain (0/1)
            headache: Severe headache (0/1)
            vomiting: Vomiting (0/1)
            swelling: Swelling in hands/feet (0/1)
            fatigue: Extreme fatigue (0/1)
        
        Returns:
            Dictionary with risk_score, risk_level, and recommendations
        """
        if self.model is None or self.scaler is None:
            logger.warning("Model not loaded, returning fallback prediction")
            return self._fallback_prediction()
        
        try:
            # Create feature vector
            features = np.array([
                bleeding, dizziness, fever, abdominal_pain,
                headache, vomiting, swelling, fatigue
            ], dtype=np.float32).reshape(1, -1)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Get prediction probability
            prediction_proba = self.model.predict_proba(features_scaled)[0]
            risk_score = float(prediction_proba[1])  # Probability of high risk
            
            # Determine risk level
            risk_level = self._get_risk_level(risk_score)
            
            result = {
                'risk_score': round(risk_score, 4),
                'risk_level': risk_level,
                'confidence': float(max(prediction_proba)),
                'alert_required': risk_score >= 0.7,
                'priority': self._get_priority(risk_score)
            }
            
            logger.info(f"Risk prediction: {risk_level} ({risk_score:.2%})")
            return result
            
        except Exception as e:
            logger.error(f"Error in risk prediction: {str(e)}")
            return self._fallback_prediction()
    
    def explain_risk(
        self,
        bleeding: int = 0,
        dizziness: int = 0,
        fever: int = 0,
        abdominal_pain: int = 0,
        headache: int = 0,
        vomiting: int = 0,
        swelling: int = 0,
        fatigue: int = 0
    ) -> Dict[str, Any]:
        """
        Get risk prediction with SHAP explanation
        
        Returns:
            Dictionary with prediction, explanation, and recommendations
        """
        if self.explainer is None:
            logger.warning("Explainer not available")
            return {
                'prediction': self.predict_risk(
                    bleeding=bleeding, dizziness=dizziness, fever=fever,
                    abdominal_pain=abdominal_pain, headache=headache,
                    vomiting=vomiting, swelling=swelling, fatigue=fatigue
                ),
                'explanation': {
                    'summary': 'Explainability not available',
                    'top_factors': [],
                    'reasoning': []
                },
                'recommendations': ['Consult health worker']
            }
        
        try:
            # Create feature vector
            features = np.array([
                bleeding, dizziness, fever, abdominal_pain,
                headache, vomiting, swelling, fatigue
            ], dtype=np.float32).reshape(1, -1)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Get SHAP explanation
            explanation = self.explainer.explain_prediction(
                features_scaled,
                feature_names=self.feature_names
            )
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error explaining risk: {str(e)}")
            return {
                'prediction': self.predict_risk(
                    bleeding=bleeding, dizziness=dizziness, fever=fever,
                    abdominal_pain=abdominal_pain, headache=headache,
                    vomiting=vomiting, swelling=swelling, fatigue=fatigue
                ),
                'explanation': {
                    'summary': f'Error generating explanation: {str(e)}',
                    'top_factors': [],
                    'reasoning': []
                },
                'recommendations': ['Consult health worker']
            }
    
    def batch_predict(
        self,
        samples: List[Dict[str, int]]
    ) -> List[Dict[str, Any]]:
        """
        Predict risk for multiple samples
        
        Args:
            samples: List of symptom dictionaries
        
        Returns:
            List of predictions
        """
        results = []
        for sample in samples:
            result = self.predict_risk(**sample)
            results.append(result)
        return results
    
    def _get_risk_level(self, risk_score: float) -> str:
        """Determine risk level from score"""
        if risk_score >= self.RISK_THRESHOLDS['CRITICAL']:
            return 'CRITICAL'
        elif risk_score >= self.RISK_THRESHOLDS['HIGH']:
            return 'HIGH'
        elif risk_score >= self.RISK_THRESHOLDS['MEDIUM']:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _get_priority(self, risk_score: float) -> str:
        """Determine alert priority from score"""
        if risk_score >= 0.85:
            return 'URGENT'
        elif risk_score >= 0.7:
            return 'HIGH'
        elif risk_score >= 0.5:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    @staticmethod
    def _fallback_prediction() -> Dict[str, Any]:
        """Fallback prediction when model is unavailable"""
        return {
            'risk_score': 0.5,
            'risk_level': 'MEDIUM',
            'confidence': 0.5,
            'alert_required': False,
            'priority': 'MEDIUM'
        }
        
        return prediction
