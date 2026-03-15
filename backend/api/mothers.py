from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging

from database.db import get_db
from database import models

logger = logging.getLogger(__name__)

router = APIRouter()

class MotherCreate(BaseModel):
    """Mother registration model"""
    phone: str
    name: str
    age: int
    weeks_pregnant: int
    previous_complications: bool = False
    distance_to_clinic: float  # km
    
    # Symptoms for risk assessment
    bleeding: int = 0
    dizziness: int = 0
    fever: int = 0
    abdominal_pain: int = 0
    headache: int = 0
    vomiting: int = 0
    swelling: int = 0
    fatigue: int = 0

class MotherUpdate(BaseModel):
    """Mother update model"""
    name: Optional[str] = None
    age: Optional[int] = None
    weeks_pregnant: Optional[int] = None
    previous_complications: Optional[bool] = None
    distance_to_clinic: Optional[float] = None

class MotherResponse(BaseModel):
    """Mother response model"""
    id: int
    phone: str
    name: str
    age: int
    weeks_pregnant: int
    previous_complications: bool
    distance_to_clinic: float
    current_risk_score: float
    risk_level: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/register", response_model=MotherResponse)
async def register_mother(mother: MotherCreate, db: Session = Depends(get_db)):
    """Register new mother from USSD/IVR"""
    try:
        # Check if mother already registered
        existing = db.query(models.Mother).filter(
            models.Mother.phone == mother.phone
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Mother with phone {mother.phone} already registered"
            )
        
        # Calculate risk score using explainability API
        symptoms = {
            "bleeding": mother.bleeding,
            "dizziness": mother.dizziness,
            "fever": mother.fever,
            "abdominal_pain": mother.abdominal_pain,
            "headache": mother.headache,
            "vomiting": mother.vomiting,
            "swelling": mother.swelling,
            "fatigue": mother.fatigue
        }
        
        # Import here to avoid circular imports
        import requests
        try:
            response = requests.post(
                "http://localhost:8000/api/explainability/explain",
                json=symptoms,
                timeout=10
            )
            if response.status_code == 200:
                risk_data = response.json()
                risk_score = risk_data["prediction"]["risk_score"]
                risk_level = risk_data["prediction"]["risk_level"]
            else:
                # Fallback to default
                risk_score = 0.5
                risk_level = "MEDIUM"
        except Exception as e:
            logger.warning(f"Could not calculate risk score: {str(e)}")
            risk_score = 0.5
            risk_level = "MEDIUM"
        
        # Create new mother record
        db_mother = models.Mother(
            phone=mother.phone,
            name=mother.name,
            age=mother.age,
            weeks_pregnant=mother.weeks_pregnant,
            previous_complications=mother.previous_complications,
            distance_to_clinic=mother.distance_to_clinic,
            current_risk_score=risk_score,
            risk_level=risk_level
        )
        
        db.add(db_mother)
        db.commit()
        db.refresh(db_mother)
        
        # Create symptom record
        db_symptom = models.Symptom(
            mother_id=db_mother.id,
            bleeding=bool(mother.bleeding),
            dizziness=bool(mother.dizziness),
            fever=bool(mother.fever),
            abdominal_pain=bool(mother.abdominal_pain),
            headache=bool(mother.headache),
            vomiting=bool(mother.vomiting),
            swelling=bool(mother.swelling),
            fatigue=bool(mother.fatigue)
        )
        
        db.add(db_symptom)
        db.commit()
        
        logger.info(f"Mother registered: {db_mother.id} - {mother.phone} - Risk: {risk_score:.3f} ({risk_level})")
        
        return db_mother
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error registering mother: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{mother_id}", response_model=MotherResponse)
async def get_mother(mother_id: int, db: Session = Depends(get_db)):
    """Get mother details"""
    try:
        mother = db.query(models.Mother).filter(
            models.Mother.id == mother_id
        ).first()
        
        if not mother:
            raise HTTPException(status_code=404, detail="Mother not found")
        
        return mother
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting mother: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("", response_model=List[MotherResponse])
async def list_mothers(
    clinic_id: Optional[int] = None,
    risk_level: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all mothers with optional filters"""
    try:
        query = db.query(models.Mother)
        
        if clinic_id:
            query = query.filter(models.Mother.clinic_id == clinic_id)
        
        if risk_level:
            query = query.filter(models.Mother.risk_level == risk_level)
        
        mothers = query.offset(skip).limit(limit).all()
        
        return mothers
        
    except Exception as e:
        logger.error(f"Error listing mothers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{mother_id}", response_model=MotherResponse)
async def update_mother(
    mother_id: int,
    mother_update: MotherUpdate,
    db: Session = Depends(get_db)
):
    """Update mother details"""
    try:
        db_mother = db.query(models.Mother).filter(
            models.Mother.id == mother_id
        ).first()
        
        if not db_mother:
            raise HTTPException(status_code=404, detail="Mother not found")
        
        # Update fields
        update_data = mother_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_mother, key, value)
        
        db_mother.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(db_mother)
        
        logger.info(f"Mother updated: {mother_id}")
        
        return db_mother
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating mother: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{mother_id}/symptoms", response_model=List[dict])
async def get_mother_symptoms(mother_id: int, db: Session = Depends(get_db)):
    """Get all symptoms reported by a mother"""
    try:
        symptoms = db.query(models.Symptom).filter(
            models.Symptom.mother_id == mother_id
        ).order_by(models.Symptom.created_at.desc()).all()
        
        return [
            {
                "id": s.id,
                "bleeding": s.bleeding,
                "dizziness": s.dizziness,
                "fever": s.fever,
                "pain": s.pain,
                "other_symptoms": s.other_symptoms,
                "extraction_confidence": s.extraction_confidence,
                "created_at": s.created_at.isoformat(),
                "raw_message": s.raw_message
            }
            for s in symptoms
        ]
        
    except Exception as e:
        logger.error(f"Error getting symptoms: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{mother_id}/alerts", response_model=List[dict])
async def get_mother_alerts(mother_id: int, db: Session = Depends(get_db)):
    """Get all alerts for a mother"""
    try:
        alerts = db.query(models.Alert).filter(
            models.Alert.mother_id == mother_id
        ).order_by(models.Alert.created_at.desc()).all()
        
        return [
            {
                "id": a.id,
                "risk_score": a.risk_score,
                "risk_level": a.risk_level,
                "priority": a.priority,
                "status": a.status,
                "description": a.description,
                "created_at": a.created_at.isoformat(),
                "resolved_at": a.resolved_at.isoformat() if a.resolved_at else None
            }
            for a in alerts
        ]
        
    except Exception as e:
        logger.error(f"Error getting alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    try:
        # TODO: Query from database
        return []
    except Exception as e:
        logger.error(f"Error listing mothers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
