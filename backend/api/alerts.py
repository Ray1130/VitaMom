from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging
from enum import Enum

from database.db import get_db
from database import models

logger = logging.getLogger(__name__)

router = APIRouter()

class AlertStatus(str, Enum):
    """Alert status enum"""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    RESOLVED = "RESOLVED"

class AlertPriority(str, Enum):
    """Alert priority enum"""
    URGENT = "URGENT"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    ROUTINE = "ROUTINE"

class AlertResponse(BaseModel):
    """Alert response model"""
    id: int
    mother_id: int
    mother_name: str
    mother_phone: str
    risk_score: float
    risk_level: str
    priority: str
    status: str
    description: str
    symptoms: List[str] = []
    created_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class AlertUpdate(BaseModel):
    """Alert update model"""
    status: Optional[str] = None
    assigned_to: Optional[int] = None
    resolution_notes: Optional[str] = None

@router.get("", response_model=List[dict])
async def get_alerts(
    clinic_id: Optional[int] = None,
    status: Optional[str] = None,
    risk_level: Optional[str] = None,
    priority: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get alerts for CHW dashboard
    
    Can filter by:
    - clinic_id
    - status (OPEN, ASSIGNED, RESOLVED)
    - risk_level (HIGH, MEDIUM, LOW)
    - priority (URGENT, HIGH, MEDIUM, LOW, ROUTINE)
    """
    try:
        logger.info(f"Getting alerts with filter risk_level={risk_level}")
        
        # Build query WITHOUT join (we'll get mother data later)
        query = db.query(models.Alert)
        
        if status:
            query = query.filter(models.Alert.status == status)
        
        if risk_level:
            query = query.filter(models.Alert.risk_level == risk_level)
        
        if priority:
            query = query.filter(models.Alert.priority == priority)
        
        # Order by created_at
        alerts = query.order_by(
            models.Alert.created_at.desc()
        ).offset(skip).limit(limit).all()
        
        logger.info(f"Found {len(alerts)} alerts matching filters")
        
        # Build response with mother details and symptoms
        response = []
        for alert in alerts:
            mother = db.query(models.Mother).filter(
                models.Mother.id == alert.mother_id
            ).first()
            
            # Handle clinic_id filter here
            if clinic_id and mother and mother.clinic_id != clinic_id:
                continue
            
            # Get latest symptoms for this mother
            symptoms_list = []
            if mother:
                symptoms = db.query(models.Symptom).filter(
                    models.Symptom.mother_id == mother.id
                ).order_by(models.Symptom.created_at.desc()).first()
                
                if symptoms:
                    if symptoms.bleeding: symptoms_list.append('bleeding')
                    if symptoms.dizziness: symptoms_list.append('dizziness')
                    if symptoms.fever: symptoms_list.append('fever')
                    if symptoms.abdominal_pain: symptoms_list.append('abdominal_pain')
                    if symptoms.headache: symptoms_list.append('headache')
                    if symptoms.vomiting: symptoms_list.append('vomiting')
                    if symptoms.swelling: symptoms_list.append('swelling')
                    if symptoms.fatigue: symptoms_list.append('fatigue')
                
                response.append({
                    "id": alert.id,
                    "mother_id": alert.mother_id,
                    "mother_name": mother.name,
                    "mother_phone": mother.phone,
                    "risk_score": alert.risk_score,
                    "risk_level": alert.risk_level,
                    "priority": alert.priority,
                    "status": alert.status,
                    "description": alert.description,
                    "symptoms": symptoms_list,
                    "created_at": alert.created_at.isoformat(),
                    "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None
                })
        
        logger.info(f"Returning {len(response)} alerts with symptoms")
        return response
        
    except Exception as e:
        logger.error(f"Error getting alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: int, db: Session = Depends(get_db)):
    """Get alert details"""
    try:
        alert = db.query(models.Alert).filter(
            models.Alert.id == alert_id
        ).first()
        
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        mother = db.query(models.Mother).filter(
            models.Mother.id == alert.mother_id
        ).first()
        
        return {
            "id": alert.id,
            "mother_id": alert.mother_id,
            "mother_name": mother.name if mother else "Unknown",
            "mother_phone": mother.phone if mother else "Unknown",
            "risk_score": alert.risk_score,
            "risk_level": alert.risk_level,
            "priority": alert.priority,
            "status": alert.status,
            "description": alert.description,
            "created_at": alert.created_at,
            "resolved_at": alert.resolved_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting alert: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: int,
    alert_update: AlertUpdate,
    db: Session = Depends(get_db)
):
    """Update alert status and details"""
    try:
        alert = db.query(models.Alert).filter(
            models.Alert.id == alert_id
        ).first()
        
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        # Update fields
        if alert_update.status:
            alert.status = alert_update.status
            if alert_update.status == "RESOLVED" and not alert.resolved_at:
                alert.resolved_at = datetime.utcnow()
        
        if alert_update.assigned_to:
            alert.assigned_to = alert_update.assigned_to
        
        if alert_update.resolution_notes:
            alert.resolution_notes = alert_update.resolution_notes
        
        db.commit()
        db.refresh(alert)
        
        mother = db.query(models.Mother).filter(
            models.Mother.id == alert.mother_id
        ).first()
        
        logger.info(f"Alert {alert_id} updated - status: {alert.status}")
        
        return {
            "id": alert.id,
            "mother_id": alert.mother_id,
            "mother_name": mother.name if mother else "Unknown",
            "mother_phone": mother.phone if mother else "Unknown",
            "risk_score": alert.risk_score,
            "risk_level": alert.risk_level,
            "priority": alert.priority,
            "status": alert.status,
            "description": alert.description,
            "created_at": alert.created_at,
            "resolved_at": alert.resolved_at
        }
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating alert: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{alert_id}/resolve")
async def resolve_alert(
    alert_id: int,
    notes: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Mark alert as resolved"""
    try:
        alert = db.query(models.Alert).filter(
            models.Alert.id == alert_id
        ).first()
        
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        alert.status = "RESOLVED"
        alert.resolved_at = datetime.utcnow()
        
        if notes:
            alert.resolution_notes = notes
        
        db.commit()
        db.refresh(alert)
        
        logger.info(f"Alert {alert_id} marked as RESOLVED")
        
        return {
            "id": alert.id,
            "status": alert.status,
            "resolved_at": alert.resolved_at.isoformat(),
            "message": "Alert marked as resolved"
        }
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error resolving alert: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats/summary")
async def get_alert_stats(
    clinic_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get alert statistics summary"""
    try:
        query = db.query(models.Alert)
        
        if clinic_id:
            query = query.join(models.Mother).filter(
                models.Mother.clinic_id == clinic_id
            )
        
        total_alerts = query.count()
        open_alerts = query.filter(models.Alert.status == "OPEN").count()
        high_priority = query.filter(
            models.Alert.priority.in_(["URGENT", "HIGH"])
        ).count()
        
        return {
            "total_alerts": total_alerts,
            "open_alerts": open_alerts,
            "high_priority_alerts": high_priority,
            "resolved_alerts": query.filter(models.Alert.status == "RESOLVED").count()
        }
        
    except Exception as e:
        logger.error(f"Error getting alert stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
        # TODO: Update database
        return {"status": "resolved", "alert_id": alert_id}
    except Exception as e:
        logger.error(f"Error resolving alert: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{alert_id}/assign")
async def assign_alert(alert_id: int, chw_id: int):
    """Assign alert to CHW"""
    try:
        # TODO: Update database
        return {"status": "assigned", "alert_id": alert_id, "chw_id": chw_id}
    except Exception as e:
        logger.error(f"Error assigning alert: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
