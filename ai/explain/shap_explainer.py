"""
Explainability Engine - Feature Importance Based Explanations
Provides human-interpretable explanations using scikit-learn feature importance
(Simplified version without SHAP dependency)
"""

import logging
import pickle
import numpy as np
from typing import Dict, List, Any, Optional
from pathlib import Path
import json

logger = logging.getLogger(__name__)

# Feature risk interpretations
FEATURE_INTERPRETATIONS = {
    'bleeding': {
        'description': 'Vaginal bleeding',
        'severity': 'critical',
        'risk_factor': True,
        'threshold': 0.5
    },
    'dizziness': {
        'description': 'Dizziness or lightheadedness',
        'severity': 'high',
        'risk_factor': True,
        'threshold': 0.5
    },
    'fever': {
        'description': 'High temperature/fever',
        'severity': 'high',
        'risk_factor': True,
        'threshold': 0.5
    },
    'abdominal_pain': {
        'description': 'Abdominal or belly pain',
        'severity': 'high',
        'risk_factor': True,
        'threshold': 0.5
    },
    'headache': {
        'description': 'Severe headache',
        'severity': 'medium',
        'risk_factor': True,
        'threshold': 0.5
    },
    'vomiting': {
        'description': 'Persistent vomiting',
        'severity': 'medium',
        'risk_factor': True,
        'threshold': 0.5
    },
    'swelling': {
        'description': 'Swelling in hands/feet',
        'severity': 'medium',
        'risk_factor': True,
        'threshold': 0.5
    },
    'fatigue': {
        'description': 'Extreme fatigue',
        'severity': 'low',
        'risk_factor': False,
        'threshold': 0.5
    }
}

class ShapExplainer:
    """
    Feature Importance-based model explainability for risk prediction
    Uses scikit-learn's feature importance for interpretable insights
    """
    
    def __init__(self, model=None, scaler=None, feature_names: Optional[List[str]] = None):
        """
        Initialize explainer
        
        Args:
            model: Trained scikit-learn model
            scaler: Fitted StandardScaler
            feature_names: List of feature names
        """
        self.model = model
        self.scaler = scaler
        self.feature_names = feature_names
        self.feature_importances = None
        
        if model is not None:
            self._initialize_feature_importance()
    
    def _initialize_feature_importance(self) -> None:
        """Extract feature importance from model"""
        try:
            if hasattr(self.model, 'feature_importances_'):
                self.feature_importances = self.model.feature_importances_
                logger.info("✓ Feature importance extracted successfully")
            else:
                logger.warning("Model type doesn't support feature importance")
                
        except Exception as e:
            logger.error(f"Error extracting feature importance: {str(e)}")
            self.feature_importances = None
    
    def explain_prediction(
        self,
        features: np.ndarray,
        feature_names: Optional[List[str]] = None,
        background_data: Optional[np.ndarray] = None
    ) -> Dict[str, Any]:
        """
        Generate explanation for a single prediction using feature importance
        
        Args:
            features: Feature vector (single sample)
            feature_names: Feature names (optional)
            background_data: Unused (kept for compatibility)
        
        Returns:
            Comprehensive explanation dict
        """
        try:
            # Ensure features is 2D
            if features.ndim == 1:
                features = features.reshape(1, -1)
            
            feature_names = feature_names or self.feature_names or [f"Feature{i}" for i in range(features.shape[1])]
            
            # Get prediction probability
            prediction_proba = self.model.predict_proba(features)[0]
            risk_score = float(prediction_proba[1])  # Probability of high risk
            
            # Generate feature importance explanation
            importance_explanation = {}
            if self.feature_importances is not None:
                importance_explanation = self._get_feature_importance(features, feature_names)
            
            # Generate human-readable reasoning
            reasoning = self._generate_reasoning(features[0], feature_names)
            
            # Get risk level
            risk_level = self._get_risk_level(risk_score)
            
            # Get recommendations
            recommendations = self._get_recommendations(features[0], feature_names, risk_score)
            
            explanation = {
                'prediction': {
                    'risk_score': risk_score,
                    'risk_level': risk_level,
                    'confidence': float(max(prediction_proba))
                },
                'explanation': {
                    'summary': importance_explanation.get('summary', 'Model predicts high risk based on symptom patterns'),
                    'top_factors': importance_explanation.get('top_factors', []),
                    'feature_contributions': importance_explanation.get('feature_contributions', []),
                    'reasoning': reasoning
                },
                'recommendations': recommendations,
                'alert_required': risk_score >= 0.7,
                'priority': self._get_priority(risk_score)
            }
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error explaining prediction: {str(e)}")
            return self._fallback_explanation(features.shape[1])
    
    def _get_feature_importance(self, features: np.ndarray, feature_names: List[str]) -> Dict[str, Any]:
        """
        Use feature importance for explanation
        
        Args:
            features: Feature vector
            feature_names: Feature names
        
        Returns:
            Feature importance-based explanation
        """
        try:
            if self.feature_importances is None:
                return {}
            
            # Create feature importance mapping
            importance_dict = {}
            for name, importance in zip(feature_names, self.feature_importances):
                importance_dict[name] = {
                    'importance': float(importance),
                    'contribution': 'key risk factor' if importance > 0.1 else 'minor factor'
                }
            
            # Get top contributing factors
            sorted_features = sorted(
                importance_dict.items(),
                key=lambda x: x[1]['importance'],
                reverse=True
            )
            
            # Get active symptoms and their importance
            top_factors = []
            feature_dict = dict(zip(feature_names, features.flatten()))
            
            for name, info in sorted_features[:5]:
                if feature_dict.get(name, 0) >= 0.5:  # If symptom is present
                    top_factors.append({
                        'factor': name,
                        'importance': info['importance'],
                        'contribution': info['contribution'],
                        'present': feature_dict.get(name, 0) >= 0.5
                    })
            
            # Generate summary
            summary = f"Model identified {len(top_factors)} risk factors in patient assessment"
            
            return {
                'summary': summary,
                'top_factors': top_factors,
                'feature_contributions': importance_dict
            }
            
        except Exception as e:
            logger.error(f"Error calculating feature importance: {str(e)}")
            return {}
    
    def _generate_reasoning(self, features: np.ndarray, feature_names: List[str]) -> List[str]:
        """
        Generate human-readable reasoning for the prediction
        
        Args:
            features: Feature vector
            feature_names: Feature names
        
        Returns:
            List of reasoning statements
        """
        reasoning = []
        
        # Create feature mapping
        feature_dict = dict(zip(feature_names, features))
        
        # Check critical symptoms
        for symptom, interpretation in FEATURE_INTERPRETATIONS.items():
            if symptom in feature_dict:
                value = feature_dict[symptom]
                if value >= interpretation['threshold']:
                    interpretation_text = interpretation['description']
                    severity = interpretation['severity']
                    
                    if severity == 'critical':
                        reasoning.append(f"⚠️ CRITICAL: {interpretation_text} detected - requires immediate attention")
                    elif severity == 'high':
                        reasoning.append(f"⚠️ WARNING: {interpretation_text} is a significant risk factor")
                    elif severity == 'medium':
                        reasoning.append(f"⚠️ CAUTION: {interpretation_text} may indicate complications")
                    else:
                        reasoning.append(f"ℹ️ {interpretation_text} noted in assessment")
        
        if not reasoning:
            reasoning.append("✓ No major warning signs detected - appears to be low risk")
        
        return reasoning
    
    def _get_risk_level(self, risk_score: float) -> str:
        """
        Determine risk level from risk score
        
        Args:
            risk_score: Probability of high risk (0-1)
        
        Returns:
            Risk level string
        """
        if risk_score >= 0.8:
            return "CRITICAL"
        elif risk_score >= 0.7:
            return "HIGH"
        elif risk_score >= 0.5:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_priority(self, risk_score: float) -> str:
        """
        Determine alert priority from risk score
        
        Args:
            risk_score: Probability of high risk (0-1)
        
        Returns:
            Priority level
        """
        if risk_score >= 0.85:
            return "URGENT"
        elif risk_score >= 0.7:
            return "HIGH"
        elif risk_score >= 0.5:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_recommendations(
        self,
        features: np.ndarray,
        feature_names: List[str],
        risk_score: float
    ) -> List[str]:
        """
        Generate health recommendations based on risk profile
        
        Args:
            features: Feature vector
            feature_names: Feature names
            risk_score: Risk probability
        
        Returns:
            List of recommendations
        """
        recommendations = []
        feature_dict = dict(zip(feature_names, features))
        
        # Generate recommendations based on symptoms
        if feature_dict.get('bleeding', 0) >= 0.5:
            recommendations.append("🚨 Seek immediate medical attention - vaginal bleeding is a warning sign")
            recommendations.append("Do not attempt self-treatment")
            recommendations.append("Go to nearest health facility or call emergency services")
        
        if feature_dict.get('dizziness', 0) >= 0.5:
            recommendations.append("Monitor closely - dizziness may indicate blood pressure issues")
            recommendations.append("Rest in a cool, well-ventilated area")
            recommendations.append("Drink water and eat light meals")
        
        if feature_dict.get('fever', 0) >= 0.5:
            recommendations.append("Check temperature regularly")
            recommendations.append("Consult health worker about possible infection")
            recommendations.append("Keep hydrated")
        
        if feature_dict.get('abdominal_pain', 0) >= 0.5:
            recommendations.append("Note the location and severity of pain")
            recommendations.append("Avoid heavy lifting or strenuous activity")
            recommendations.append("Contact health facility if pain worsens")
        
        if feature_dict.get('vomiting', 0) >= 0.5:
            recommendations.append("Monitor for dehydration")
            recommendations.append("Small, frequent meals may help")
            recommendations.append("Inform health worker at next visit")
        
        if feature_dict.get('swelling', 0) >= 0.5:
            recommendations.append("Elevate legs when possible")
            recommendations.append("Reduce salt intake")
            recommendations.append("Swelling in hands/face with headache needs urgent evaluation")
        
        # Risk-level recommendations
        if risk_score >= 0.7:
            recommendations.insert(0, "🔴 HIGH RISK: Schedule urgent health facility visit")
        elif risk_score >= 0.5:
            recommendations.insert(0, "🟡 MEDIUM RISK: Schedule health facility visit within 24-48 hours")
        else:
            recommendations.insert(0, "🟢 LOW RISK: Continue routine prenatal care")
        
        return recommendations
    
    def _fallback_explanation(self, n_features: int) -> Dict[str, Any]:
        """Fallback explanation when SHAP is unavailable"""
        return {
            'prediction': {
                'risk_score': 0.5,
                'risk_level': 'MEDIUM',
                'confidence': 0.5
            },
            'explanation': {
                'summary': 'Unable to calculate detailed SHAP explanation',
                'top_factors': [],
                'feature_contributions': {},
                'reasoning': ['Fallback prediction mode in effect']
            },
            'recommendations': ['Consult health worker for assessment'],
            'alert_required': False,
            'priority': 'MEDIUM'
        }
    
    @staticmethod
    def load_explainer(
        model_path: str,
        scaler_path: str,
        config_path: Optional[str] = None
    ) -> 'ShapExplainer':
        """
        Load explainer from saved files
        
        Args:
            model_path: Path to saved model
            scaler_path: Path to saved scaler
            config_path: Path to saved config
        
        Returns:
            Initialized ShapExplainer instance
        """
        try:
            logger.info(f"Loading model from {model_path}...")
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            
            logger.info(f"Loading scaler from {scaler_path}...")
            with open(scaler_path, 'rb') as f:
                scaler = pickle.load(f)
            
            feature_names = None
            if config_path:
                logger.info(f"Loading config from {config_path}...")
                with open(config_path, 'rb') as f:
                    config = pickle.load(f)
                    feature_names = config.get('feature_names')
            
            logger.info("✓ Explainer loaded successfully")
            return ShapExplainer(
                model=model,
                scaler=scaler,
                feature_names=feature_names
            )
            
        except Exception as e:
            logger.error(f"Error loading explainer: {str(e)}")
            raise
