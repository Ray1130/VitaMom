from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import logging
from datetime import datetime

from database.db import get_db
from database import models
from services.nlp_service import nlp_service

logger = logging.getLogger(__name__)

router = APIRouter()

class SMSMessage(BaseModel):
    """SMS message model"""
    phone: str
    message: str
    timestamp: Optional[str] = None

class SMSResponse(BaseModel):
    """SMS response model"""
    status: str
    message: str
    risk_score: Optional[float] = None
    risk_level: Optional[str] = None
    detected_symptoms: Optional[list] = None
    alert_id: Optional[int] = None

@router.post("/receive", response_model=SMSResponse)
async def receive_sms(sms: SMSMessage, db: Session = Depends(get_db)):
    """
    Receive SMS from Communication Gateway
    
    Flow:
    1. Identify mother from phone number
    2. Extract symptoms using NLP
    3. Predict risk score
    4. Save to database
    5. Create alert if high risk
    """
    try:
        # Step 1: Lookup mother by phone
        mother = db.query(models.Mother).filter(
            models.Mother.phone == sms.phone
        ).first()
        
        if not mother:
            logger.warning(f"Mother not found for phone: {sms.phone}")
            raise HTTPException(
                status_code=404,
                detail=f"Mother not registered with phone: {sms.phone}"
            )
        
        # Step 2: Extract symptoms and predict risk using NLP
        nlp_result = nlp_service.process_symptom_message(
            text=sms.message,
            age=mother.age,
            weeks_pregnant=mother.weeks_pregnant,
            previous_complications=mother.previous_complications
        )
        
        # Step 3: Save symptom record to database
        symptom_record = models.Symptom(
            mother_id=mother.id,
            bleeding=nlp_result["symptoms"].get("bleeding", 0) > 0.5,
            dizziness=nlp_result["symptoms"].get("dizziness", 0) > 0.5,
            fever=nlp_result["symptoms"].get("fever", 0) > 0.5,
            abdominal_pain=nlp_result["symptoms"].get("abdominal_pain", 0) > 0.5,
            headache=nlp_result["symptoms"].get("headache", 0) > 0.5,
            vomiting=nlp_result["symptoms"].get("vomiting", 0) > 0.5,
            swelling=nlp_result["symptoms"].get("swelling", 0) > 0.5,
            fatigue=nlp_result["symptoms"].get("fatigue", 0) > 0.5,
            raw_message=sms.message,
            extraction_confidence=nlp_result["extraction_confidence"]
        )
        db.add(symptom_record)
        
        # Step 4: Update mother's risk score
        mother.current_risk_score = nlp_result["risk_score"]
        mother.risk_level = nlp_result["risk_level"]
        
        # Step 5: Create alert if medium or high risk (>= 0.5)
        alert = None
        if nlp_result["risk_score"] >= 0.5:  # MEDIUM RISK or higher
            alert = models.Alert(
                mother_id=mother.id,
                risk_score=nlp_result["risk_score"],
                risk_level=nlp_result["risk_level"],
                priority="URGENT" if nlp_result["risk_score"] >= 0.85 else ("HIGH" if nlp_result["risk_score"] >= 0.7 else "MEDIUM"),
                status="OPEN",
                description=nlp_result["explanation"]
            )
            db.add(alert)
            logger.info(f"ALERT created for mother {mother.id}: {nlp_result['risk_score']:.3f} ({nlp_result['risk_level']})")
        
        # Commit all changes
        db.commit()
        
        # Reload to get alert ID if created
        if alert:
            db.refresh(alert)
        
        return SMSResponse(
            status="processed",
            message=nlp_result["explanation"],
            risk_score=nlp_result["risk_score"],
            risk_level=nlp_result["risk_level"],
            detected_symptoms=nlp_result["detected_symptoms"],
            alert_id=alert.id if alert else None
        )
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing SMS: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/send-reminder")
async def send_reminder(phone: str, db: Session = Depends(get_db)):
    """Send appointment reminder SMS"""
    try:
        # Lookup mother
        mother = db.query(models.Mother).filter(
            models.Mother.phone == phone
        ).first()
        
        if not mother:
            raise HTTPException(status_code=404, detail="Mother not found")
        
        # TODO: Integrate with SMS gateway (e.g., Twilio, Africa's Talking)
        logger.info(f"Reminder SMS sent to {phone}")
        
        return {
            "status": "sent",
            "phone": phone,
            "message": f"Hi {mother.name}, time for your antenatal checkup. Visit your nearest clinic.",
            "timestamp": datetime.utcnow().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending SMS: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
