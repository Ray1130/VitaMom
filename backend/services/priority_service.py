"""
Priority Service
Determines priority for CHW follow-up based on risk and other factors
"""

from typing import List, Dict, Any
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class PriorityLevel(str, Enum):
    """Priority levels for CHW follow-up"""
    URGENT = "URGENT"      # High risk + recent symptoms
    HIGH = "HIGH"          # High risk score
    MEDIUM = "MEDIUM"      # Medium risk
    LOW = "LOW"            # Low risk
    ROUTINE = "ROUTINE"    # Regular check-in

class PriorityService:
    """Determine priority for CHW intervention"""
    
    @staticmethod
    def calculate_priority(
        risk_score: float,
        symptom_severity: float,
        days_since_last_contact: int,
        distance_to_clinic: float
    ) -> Dict[str, Any]:
        """
        Calculate priority for CHW follow-up
        
        Factors:
        1. Risk score (0-1)
        2. Symptom severity (0-1)
        3. Days since last contact
        4. Distance to clinic (accessibility)
        
        Returns:
            Priority level and recommendation
        """
        try:
            # Calculate priority score
            score = (
                risk_score * 0.5 +              # 50% weight on risk
                symptom_severity * 0.3 +       # 30% weight on symptoms
                (days_since_last_contact / 30) * 0.1 +  # 10% weight on contact
                (min(distance_to_clinic, 50) / 50) * 0.1  # 10% weight on distance
            )
            
            # Determine priority level
            if score >= 0.85:
                priority = PriorityLevel.URGENT
                reason = "High risk + recent symptoms - immediate action needed"
            elif score >= 0.7:
                priority = PriorityLevel.HIGH
                reason = "High risk - urgent follow-up recommended"
            elif score >= 0.5:
                priority = PriorityLevel.MEDIUM
                reason = "Medium risk - schedule follow-up"
            elif score >= 0.2:
                priority = PriorityLevel.LOW
                reason = "Low risk - routine monitoring"
            else:
                priority = PriorityLevel.ROUTINE
                reason = "Routine check-in"
            
            return {
                'priority': priority.value,
                'score': round(score, 3),
                'reason': reason,
                'recommended_action': get_recommended_action(priority)
            }
            
        except Exception as e:
            logger.error(f"Error calculating priority: {str(e)}")
            raise
    
    @staticmethod
    def rank_mothers_by_priority(mothers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank mothers by priority for CHW dashboard"""
        # TODO: Implement ranking logic
        return sorted(
            mothers,
            key=lambda m: m.get('risk_score', 0),
            reverse=True
        )

def get_recommended_action(priority: PriorityLevel) -> str:
    """Get recommended action for each priority level"""
    actions = {
        PriorityLevel.URGENT: "Make phone call immediately + home visit within 24h",
        PriorityLevel.HIGH: "Phone call today + home visit this week",
        PriorityLevel.MEDIUM: "Phone call this week + schedule clinic visit",
        PriorityLevel.LOW: "SMS reminder + routine clinic visit",
        PriorityLevel.ROUTINE: "Scheduled check-in at next clinic session"
    }
    return actions.get(priority, "Unknown action")
