"""
Feature Builder Service
Converts raw data into feature vectors for risk prediction
"""

from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class FeatureBuilder:
    """Build feature vectors from mother and symptom data"""
    
    # Feature indices for consistency
    FEATURE_NAMES = [
        'age',
        'weeks_pregnant',
        'distance_to_clinic',
        'previous_complication',
        'bleeding',
        'dizziness',
        'fever',
        'pain'
    ]
    
    @staticmethod
    def build_features(
        age: int,
        weeks_pregnant: int,
        distance_to_clinic: float,
        previous_complication: bool,
        symptom_vector: List[int]
    ) -> List[float]:
        """
        Build feature vector for risk prediction
        
        Args:
            age: Mother's age
            weeks_pregnant: Current week of pregnancy
            distance_to_clinic: Distance in km
            previous_complication: Has previous complication? (0/1)
            symptom_vector: [bleeding, dizziness, fever, pain] as 0/1
        
        Returns:
            List of features ready for model prediction
        
        Example:
            >>> features = FeatureBuilder.build_features(
            ...     age=37,
            ...     weeks_pregnant=20,
            ...     distance_to_clinic=5.0,
            ...     previous_complication=True,
            ...     symptom_vector=[1, 1, 0, 0]
            ... )
            >>> # Output: [37, 20, 5.0, 1, 1, 1, 0, 0]
        """
        try:
            features = [
                float(age),
                float(weeks_pregnant),
                float(distance_to_clinic),
                float(previous_complication),
                *symptom_vector
            ]
            
            logger.info(f"Built features: {features}")
            return features
            
        except Exception as e:
            logger.error(f"Error building features: {str(e)}")
            raise
    
    @staticmethod
    def normalize_features(features: List[float]) -> List[float]:
        """
        Normalize features to 0-1 range
        This should match the normalization used during training
        """
        # TODO: Implement proper normalization
        # For now, return as-is
        return features
    
    @staticmethod
    def explain_features(features: Dict[str, Any]) -> str:
        """Generate human-readable feature explanation"""
        explanation = f"""
Feature Vector Explanation:
- Age: {features.get('age')} years
- Weeks pregnant: {features.get('weeks_pregnant')}
- Distance to clinic: {features.get('distance_to_clinic')} km
- Previous complications: {'Yes' if features.get('previous_complication') else 'No'}
- Bleeding reported: {'Yes' if features.get('bleeding') else 'No'}
- Dizziness reported: {'Yes' if features.get('dizziness') else 'No'}
- Fever reported: {'Yes' if features.get('fever') else 'No'}
- Pain reported: {'Yes' if features.get('pain') else 'No'}
        """
        return explanation.strip()
