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

def build_symptom_message(mother_data):
    """Build raw message from symptoms and additional text"""
    symptoms_list = []
    
    if mother_data.bleeding: symptoms_list.append("bleeding")
    if mother_data.dizziness: symptoms_list.append("dizziness")
    if mother_data.fever: symptoms_list.append("fever")
    if mother_data.abdominal_pain: symptoms_list.append("abdominal pain")
    if mother_data.headache: symptoms_list.append("headache")
    if mother_data.vomiting: symptoms_list.append("vomiting")
    if mother_data.swelling: symptoms_list.append("swelling")
    if mother_data.fatigue: symptoms_list.append("fatigue")
    
    message = ", ".join(symptoms_list)
    
    if mother_data.additional_symptoms and mother_data.additional_symptoms.strip():
        if message:
            message += f". Additional symptoms: {mother_data.additional_symptoms.strip()}"
        else:
            message = mother_data.additional_symptoms.strip()
    
    return message or "No symptoms reported"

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
    
    # Additional symptoms text input
    additional_symptoms: Optional[str] = None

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
        # Check if mother already registered - UPDATE instead of error
        existing = db.query(models.Mother).filter(
            models.Mother.phone == mother.phone
        ).first()
        
        if existing:
            # UPDATE existing record instead of failing
            logger.info(f"Updating existing mother registration: {existing.phone}")
            
            # Calculate new risk score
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
                    risk_score = 0.5
                    risk_level = "MEDIUM"
            except Exception as e:
                logger.warning(f"Could not calculate risk score: {str(e)}")
                risk_score = 0.5
                risk_level = "MEDIUM"
            
            # Update mother record
            existing.name = mother.name
            existing.age = mother.age
            existing.weeks_pregnant = mother.weeks_pregnant
            existing.previous_complications = mother.previous_complications
            existing.distance_to_clinic = mother.distance_to_clinic
            existing.current_risk_score = risk_score
            existing.risk_level = risk_level
            
            db.commit()
            db.refresh(existing)
            
            # Update symptom record
            symptom = db.query(models.Symptom).filter(
                models.Symptom.mother_id == existing.id
            ).first()
            
            if symptom:
                symptom.bleeding = bool(mother.bleeding)
                symptom.dizziness = bool(mother.dizziness)
                symptom.fever = bool(mother.fever)
                symptom.abdominal_pain = bool(mother.abdominal_pain)
                symptom.headache = bool(mother.headache)
                symptom.vomiting = bool(mother.vomiting)
                symptom.swelling = bool(mother.swelling)
                symptom.fatigue = bool(mother.fatigue)
                symptom.raw_message = build_symptom_message(mother)
                symptom.extraction_confidence = 0.9  # High confidence for direct input
            else:
                symptom = models.Symptom(
                    mother_id=existing.id,
                    bleeding=bool(mother.bleeding),
                    dizziness=bool(mother.dizziness),
                    fever=bool(mother.fever),
                    abdominal_pain=bool(mother.abdominal_pain),
                    headache=bool(mother.headache),
                    vomiting=bool(mother.vomiting),
                    swelling=bool(mother.swelling),
                    fatigue=bool(mother.fatigue),
                    raw_message=build_symptom_message(mother),
                    extraction_confidence=0.9
                )
                db.add(symptom)
            
            db.commit()
            
            # Create/update alert if risk >= 0.5
            alert = db.query(models.Alert).filter(
                models.Alert.mother_id == existing.id,
                models.Alert.status == "OPEN"
            ).first()
            
            if risk_score >= 0.5:
                if alert:
                    # Update existing alert
                    alert.risk_score = risk_score
                    alert.risk_level = risk_level
                    alert.priority = "URGENT" if risk_score >= 0.85 else ("HIGH" if risk_score >= 0.7 else "MEDIUM")
                else:
                    # Create new alert
                    alert = models.Alert(
                        mother_id=existing.id,
                        risk_score=risk_score,
                        risk_level=risk_level,
                        priority="URGENT" if risk_score >= 0.85 else ("HIGH" if risk_score >= 0.7 else "MEDIUM"),
                        status="OPEN",
                        description=f"Updated registration with {len([s for s in [mother.bleeding, mother.dizziness, mother.fever, mother.abdominal_pain, mother.headache, mother.vomiting, mother.swelling, mother.fatigue] if s])} symptoms"
                    )
                    db.add(alert)
                
                db.commit()
            
            logger.info(f"Mother updated: {existing.id} - {existing.phone} - Risk: {risk_score:.3f} ({risk_level})")
            return existing
        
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
            fatigue=bool(mother.fatigue),
            raw_message=build_symptom_message(mother),
            extraction_confidence=0.9
        )
        
        db.add(db_symptom)
        db.commit()
        
        # ✨ NEW: Create alert if risk >= 0.5 (MEDIUM or HIGH risk)
        if risk_score >= 0.5:
            alert = models.Alert(
                mother_id=db_mother.id,
                risk_score=risk_score,
                risk_level=risk_level,
                priority="URGENT" if risk_score >= 0.85 else ("HIGH" if risk_score >= 0.7 else "MEDIUM"),
                status="OPEN",
                description=f"Registered with {len([s for s in [mother.bleeding, mother.dizziness, mother.fever, mother.abdominal_pain, mother.headache, mother.vomiting, mother.swelling, mother.fatigue] if s])} symptoms"
            )
            db.add(alert)
            db.commit()
            logger.info(f"Alert created for mother {db_mother.id}: Risk {risk_score:.3f} ({risk_level})")
        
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
                "abdominal_pain": s.abdominal_pain,
                "headache": s.headache,
                "vomiting": s.vomiting,
                "swelling": s.swelling,
                "fatigue": s.fatigue,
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

@router.delete("/{mother_id}")
async def delete_mother(mother_id: int, db: Session = Depends(get_db)):
    """Delete a mother and all related data (alerts, symptoms)"""
    try:
        mother = db.query(models.Mother).filter(
            models.Mother.id == mother_id
        ).first()
        
        if not mother:
            raise HTTPException(status_code=404, detail="Mother not found")
        
        # Delete alerts
        db.query(models.Alert).filter(
            models.Alert.mother_id == mother_id
        ).delete()
        
        # Delete symptoms
        db.query(models.Symptom).filter(
            models.Symptom.mother_id == mother_id
        ).delete()
        
        # Delete mother
        db.delete(mother)
        db.commit()
        
        logger.info(f"Mother deleted: {mother_id} - {mother.phone}")
        
        return {"status": "deleted", "mother_id": mother_id, "phone": mother.phone}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting mother: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/phone/{phone}")
async def delete_mother_by_phone(phone: str, db: Session = Depends(get_db)):
    """Delete a mother by phone number"""
    try:
        mother = db.query(models.Mother).filter(
            models.Mother.phone == phone
        ).first()
        
        if not mother:
            raise HTTPException(status_code=404, detail=f"Mother with phone {phone} not found")
        
        # Delete alerts
        db.query(models.Alert).filter(
            models.Alert.mother_id == mother.id
        ).delete()
        
        # Delete symptoms
        db.query(models.Symptom).filter(
            models.Symptom.mother_id == mother.id
        ).delete()
        
        # Delete mother
        db.delete(mother)
        db.commit()
        
        logger.info(f"Mother deleted: {mother.id} - {phone}")
        
        return {"status": "deleted", "phone": phone}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting mother: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
