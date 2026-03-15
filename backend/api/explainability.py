"""
Explainability API Endpoints
Provides AI explanations for risk predictions using SHAP
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import numpy as np
import logging
import pickle
from pathlib import Path

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/explainability", tags=["explainability"])

# Model and explainer will be loaded on startup
_explainer = None
_scaler = None
_feature_names = None

def get_explainer():
    """Get cached explainer instance"""
    global _explainer
    if _explainer is None:
        load_explainer()
    return _explainer

def load_explainer():
    """Load explainer from disk"""
    global _explainer, _scaler, _feature_names
    
    try:
        model_path = Path(__file__).parent.parent / "model" / "risk_model.pkl"
        scaler_path = Path(__file__).parent.parent / "model" / "risk_scaler.pkl"
        config_path = Path(__file__).parent.parent / "model" / "risk_model_config.pkl"
        
        if not model_path.exists():
            logger.warning(f"Risk model not found at {model_path}")
            return
        
        # Import here to avoid circular imports
        from ai.explain.shap_explainer import ShapExplainer
        
        _explainer = ShapExplainer.load_explainer(
            str(model_path),
            str(scaler_path),
            str(config_path)
        )
        
        # Load scaler
        with open(scaler_path, 'rb') as f:
            _scaler = pickle.load(f)
        
        # Load feature names
        with open(config_path, 'rb') as f:
            config = pickle.load(f)
            _feature_names = config.get('feature_names')
        
        logger.info("✓ Explainer loaded successfully")
        
    except Exception as e:
        logger.error(f"Error loading explainer: {str(e)}")
        _explainer = None

# Pydantic models
class SymptomInput(BaseModel):
    """Symptom input for risk assessment"""
    bleeding: int = 0
    dizziness: int = 0
    fever: int = 0
    abdominal_pain: int = 0
    headache: int = 0
    vomiting: int = 0
    swelling: int = 0
    fatigue: int = 0
    
    class Config:
        json_schema_extra = {
            "example": {
                "bleeding": 1,
                "dizziness": 0,
                "fever": 0,
                "abdominal_pain": 1,
                "headache": 0,
                "vomiting": 0,
                "swelling": 0,
                "fatigue": 0
            }
        }

class ExplanationResponse(BaseModel):
    """Risk explanation response"""
    prediction: Dict[str, Any]
    explanation: Dict[str, Any]
    recommendations: List[str]
    alert_required: bool
    priority: str

class BatchExplanationRequest(BaseModel):
    """Batch explanation request"""
    samples: List[SymptomInput]

class BatchExplanationResponse(BaseModel):
    """Batch explanation response"""
    explanations: List[ExplanationResponse]
    total_high_risk: int
    total_medium_risk: int
    total_low_risk: int

# Endpoints

@router.post("/explain", response_model=ExplanationResponse)
async def explain_prediction(symptoms: SymptomInput) -> ExplanationResponse:
    """
    Get explanation for a single risk prediction
    
    Provides:
    - Risk score and level
    - SHAP-based feature contributions
    - Clinical reasoning
    - Health recommendations
    - Alert priority
    """
    try:
        explainer = get_explainer()
        
        if explainer is None:
            raise HTTPException(
                status_code=503,
                detail="Risk model not available. Please train the model first."
            )
        
        # Convert input to feature array
        features = np.array([
            symptoms.bleeding,
            symptoms.dizziness,
            symptoms.fever,
            symptoms.abdominal_pain,
            symptoms.headache,
            symptoms.vomiting,
            symptoms.swelling,
            symptoms.fatigue
        ], dtype=np.float32).reshape(1, -1)
        
        # Scale features
        features_scaled = _scaler.transform(features)
        
        # Get explanation
        explanation = explainer.explain_prediction(
            features_scaled,
            feature_names=_feature_names
        )
        
        return ExplanationResponse(
            prediction=explanation['prediction'],
            explanation=explanation['explanation'],
            recommendations=explanation['recommendations'],
            alert_required=explanation['alert_required'],
            priority=explanation['priority']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error explaining prediction: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error explaining prediction: {str(e)}"
        )

@router.post("/explain_batch", response_model=BatchExplanationResponse)
async def explain_batch(request: BatchExplanationRequest) -> BatchExplanationResponse:
    """
    Get explanations for multiple predictions at once
    
    Returns:
    - Individual explanations for each sample
    - Summary statistics (high/medium/low risk counts)
    """
    try:
        explainer = get_explainer()
        
        if explainer is None:
            raise HTTPException(
                status_code=503,
                detail="Risk model not available. Please train the model first."
            )
        
        explanations = []
        risk_counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0}
        
        for symptoms in request.samples:
            # Convert to features
            features = np.array([
                symptoms.bleeding,
                symptoms.dizziness,
                symptoms.fever,
                symptoms.abdominal_pain,
                symptoms.headache,
                symptoms.vomiting,
                symptoms.swelling,
                symptoms.fatigue
            ], dtype=np.float32).reshape(1, -1)
            
            # Scale
            features_scaled = _scaler.transform(features)
            
            # Explain
            explanation = explainer.explain_prediction(
                features_scaled,
                feature_names=_feature_names
            )
            
            # Count risk levels
            risk_level = explanation['prediction']['risk_level']
            if risk_level in ['CRITICAL', 'HIGH']:
                risk_counts['HIGH'] += 1
            elif risk_level == 'MEDIUM':
                risk_counts['MEDIUM'] += 1
            else:
                risk_counts['LOW'] += 1
            
            explanations.append(ExplanationResponse(
                prediction=explanation['prediction'],
                explanation=explanation['explanation'],
                recommendations=explanation['recommendations'],
                alert_required=explanation['alert_required'],
                priority=explanation['priority']
            ))
        
        return BatchExplanationResponse(
            explanations=explanations,
            total_high_risk=risk_counts['HIGH'],
            total_medium_risk=risk_counts['MEDIUM'],
            total_low_risk=risk_counts['LOW']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error explaining batch: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error explaining batch: {str(e)}"
        )

@router.get("/model_info")
async def get_model_info():
    """
    Get information about the deployed risk model
    
    Returns:
    - Model type
    - Feature names
    - Training metrics
    - Explainability method
    """
    try:
        explainer = get_explainer()
        
        if explainer is None:
            return {
                "status": "not_trained",
                "message": "Risk model not yet trained"
            }
        
        # Load config
        config_path = Path(__file__).parent.parent / "model" / "risk_model_config.pkl"
        with open(config_path, 'rb') as f:
            config = pickle.load(f)
        
        return {
            "status": "ready",
            "model_type": "Gradient Boosting Classifier",
            "explainability": "SHAP TreeExplainer",
            "features": _feature_names,
            "feature_count": len(_feature_names),
            "metrics": config.get('metrics', {}),
            "symptom_risk_mapping": config.get('symptom_risk_mapping', {})
        }
        
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error getting model info: {str(e)}"
        )

@router.get("/features")
async def get_features():
    """
    Get list of features used by the model
    
    Returns:
    - Feature names
    - Feature descriptions
    - Interpretations
    """
    try:
        from ai.explain.shap_explainer import FEATURE_INTERPRETATIONS
        
        features_info = []
        for feature in _feature_names:
            features_info.append({
                "name": feature,
                "interpretation": FEATURE_INTERPRETATIONS.get(feature, {})
            })
        
        return {
            "total_features": len(features_info),
            "features": features_info
        }
        
    except Exception as e:
        logger.error(f"Error getting features: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error getting features: {str(e)}"
        )

@router.get("/health")
async def health_check():
    """
    Check if explainability service is available
    """
    explainer = get_explainer()
    
    if explainer is None:
        return {
            "status": "unavailable",
            "message": "Risk model not loaded. Run train_risk_model.py first."
        }
    
    return {
        "status": "healthy",
        "service": "explainability",
        "model_loaded": True,
        "features_count": len(_feature_names) if _feature_names else 0
    }
