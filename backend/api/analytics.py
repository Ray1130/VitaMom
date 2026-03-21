from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any, List
import logging
from database.db import get_db
from database import models

logger = logging.getLogger(__name__)

router = APIRouter(tags=["analytics"])


@router.get("/statistics")
async def get_statistics(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get overall system statistics for dashboard"""
    try:
        # Total mothers
        total_mothers = db.query(models.Mother).count()
        
        # Risk distribution
        high_risk = db.query(models.Mother).filter(
            models.Mother.risk_level == "HIGH"
        ).count()
        medium_risk = db.query(models.Mother).filter(
            models.Mother.risk_level == "MEDIUM"
        ).count()
        low_risk = db.query(models.Mother).filter(
            models.Mother.risk_level == "LOW"
        ).count()
        
        # Active alerts
        high_alerts = db.query(models.Alert).filter(
            models.Alert.risk_level == "HIGH",
            models.Alert.status == "OPEN"
        ).count()
        medium_alerts = db.query(models.Alert).filter(
            models.Alert.risk_level == "MEDIUM",
            models.Alert.status == "OPEN"
        ).count()
        open_alerts = db.query(models.Alert).filter(
            models.Alert.status == "OPEN"
        ).count()
        
        # Average risk score
        avg_risk = db.query(
            func.avg(models.Mother.current_risk_score)
        ).scalar() or 0
        
        # Symptoms frequency (top symptoms reported)
        symptoms = {
            'bleeding': db.query(models.Symptom).filter(models.Symptom.bleeding == True).count(),
            'dizziness': db.query(models.Symptom).filter(models.Symptom.dizziness == True).count(),
            'fever': db.query(models.Symptom).filter(models.Symptom.fever == True).count(),
            'abdominal_pain': db.query(models.Symptom).filter(models.Symptom.abdominal_pain == True).count(),
            'headache': db.query(models.Symptom).filter(models.Symptom.headache == True).count(),
            'vomiting': db.query(models.Symptom).filter(models.Symptom.vomiting == True).count(),
            'swelling': db.query(models.Symptom).filter(models.Symptom.swelling == True).count(),
            'fatigue': db.query(models.Symptom).filter(models.Symptom.fatigue == True).count(),
        }
        
        # Age distribution
        age_groups = {
            '<20': db.query(models.Mother).filter(models.Mother.age < 20).count(),
            '20-25': db.query(models.Mother).filter(
                models.Mother.age >= 20,
                models.Mother.age < 25
            ).count(),
            '25-30': db.query(models.Mother).filter(
                models.Mother.age >= 25,
                models.Mother.age < 30
            ).count(),
            '30-35': db.query(models.Mother).filter(
                models.Mother.age >= 30,
                models.Mother.age < 35
            ).count(),
            '>35': db.query(models.Mother).filter(models.Mother.age >= 35).count(),
        }
        
        # Gestational age distribution
        weeks_groups = {
            '< 12 weeks': db.query(models.Mother).filter(models.Mother.weeks_pregnant < 12).count(),
            '12-20 weeks': db.query(models.Mother).filter(
                models.Mother.weeks_pregnant >= 12,
                models.Mother.weeks_pregnant < 20
            ).count(),
            '20-28 weeks': db.query(models.Mother).filter(
                models.Mother.weeks_pregnant >= 20,
                models.Mother.weeks_pregnant < 28
            ).count(),
            '28+ weeks': db.query(models.Mother).filter(models.Mother.weeks_pregnant >= 28).count(),
        }
        
        # Mothers with previous complications
        with_complications = db.query(models.Mother).filter(
            models.Mother.previous_complications == True
        ).count()
        
        return {
            'summary': {
                'total_mothers': total_mothers,
                'total_alerts': open_alerts,
                'high_risk_count': high_risk,
                'medium_risk_count': medium_risk,
                'low_risk_count': low_risk,
                'average_risk_score': float(avg_risk),
                'urgent_alerts': high_alerts,
                'high_or_medium_alerts': high_alerts + medium_alerts,
                'mothers_with_complications': with_complications,
            },
            'risk_distribution': {
                'HIGH': high_risk,
                'MEDIUM': medium_risk,
                'LOW': low_risk,
            },
            'alert_distribution': {
                'HIGH': high_alerts,
                'MEDIUM': medium_alerts,
                'OPEN_TOTAL': open_alerts,
            },
            'symptoms_frequency': symptoms,
            'age_distribution': age_groups,
            'gestational_weeks_distribution': weeks_groups,
            'top_symptoms': sorted(
                symptoms.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5],
        }
        
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        return {
            'error': str(e),
            'summary': {},
            'risk_distribution': {},
            'alert_distribution': {},
            'symptoms_frequency': {},
            'age_distribution': {},
            'gestational_weeks_distribution': {},
            'top_symptoms': [],
        }


@router.get("/risk-timeline")
async def get_risk_timeline(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get trend of risk assessments over time"""
    try:
        # Get alerts by creation date
        alerts = db.query(models.Alert).order_by(models.Alert.created_at).all()
        
        timeline = {}
        for alert in alerts:
            date_key = alert.created_at.strftime('%Y-%m-%d')
            if date_key not in timeline:
                timeline[date_key] = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'total': 0}
            
            timeline[date_key][alert.risk_level] = timeline[date_key].get(alert.risk_level, 0) + 1
            timeline[date_key]['total'] += 1
        
        return {
            'timeline': timeline,
            'dates': sorted(timeline.keys()),
            'total_records': len(alerts),
        }
        
    except Exception as e:
        logger.error(f"Error getting risk timeline: {str(e)}")
        return {'timeline': {}, 'dates': [], 'total_records': 0}


@router.get("/high-risk-mothers")
async def get_high_risk_mothers(db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Get list of high-risk mothers for priority focus"""
    try:
        mothers = db.query(models.Mother).filter(
            models.Mother.risk_level == "HIGH"
        ).order_by(models.Mother.current_risk_score.desc()).all()
        
        result = []
        for mother in mothers:
            result.append({
                'id': mother.id,
                'name': mother.name,
                'phone': mother.phone,
                'age': mother.age,
                'weeks_pregnant': mother.weeks_pregnant,
                'risk_score': float(mother.current_risk_score),
                'risk_level': mother.risk_level,
                'previous_complications': mother.previous_complications,
                'distance_to_clinic': mother.distance_to_clinic,
            })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting high-risk mothers: {str(e)}")
        return []
