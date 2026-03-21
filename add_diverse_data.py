"""
Add diverse test alert data to the database with various risk levels and symptoms
"""
from backend.database.db import SessionLocal
from backend.database.models import Mother, Symptom, Alert
from datetime import datetime, timedelta
import random

db = SessionLocal()

# More diverse test mothers with different risk levels and symptoms
test_mothers = [
    {
        "phone": "0912111111",
        "name": "Vũ Thị Lan",
        "age": 22,
        "weeks_pregnant": 24,
        "previous_complications": False,
        "distance_to_clinic": 2.0,
        "current_risk_score": 0.95,
        "risk_level": "HIGH",
        "symptoms": {
            "bleeding": True, "fever": True, "dizziness": True,
            "abdominal_pain": True, "headache": False, "vomiting": True, "swelling": False, "fatigue": False
        },
        "alert_priority": "URGENT"
    },
    {
        "phone": "0912222222",
        "name": "Đỗ Thị Hương",
        "age": 35,
        "weeks_pregnant": 34,
        "previous_complications": True,
        "distance_to_clinic": 15.0,
        "current_risk_score": 0.8,
        "risk_level": "HIGH",
        "symptoms": {
            "bleeding": False, "fever": False, "dizziness": True,
            "abdominal_pain": True, "headache": True, "vomiting": False, "swelling": True, "fatigue": True
        },
        "alert_priority": "HIGH"
    },
    {
        "phone": "0912333333",
        "name": "Hoàng Thị Mai",
        "age": 28,
        "weeks_pregnant": 28,
        "previous_complications": False,
        "distance_to_clinic": 8.5,
        "current_risk_score": 0.72,
        "risk_level": "HIGH",
        "symptoms": {
            "bleeding": False, "fever": True, "dizziness": False,
            "abdominal_pain": True, "headache": False, "vomiting": True, "swelling": False, "fatigue": True
        },
        "alert_priority": "HIGH"
    },
    {
        "phone": "0912444444",
        "name": "Bùi Thị Thu",
        "age": 26,
        "weeks_pregnant": 32,
        "previous_complications": False,
        "distance_to_clinic": 5.0,
        "current_risk_score": 0.68,
        "risk_level": "MEDIUM",
        "symptoms": {
            "bleeding": False, "fever": True, "dizziness": True,
            "abdominal_pain": False, "headache": False, "vomiting": False, "swelling": False, "fatigue": True
        },
        "alert_priority": "MEDIUM"
    },
    {
        "phone": "0912555555",
        "name": "Trương Thị Hoa",
        "age": 31,
        "weeks_pregnant": 30,
        "previous_complications": True,
        "distance_to_clinic": 12.0,
        "current_risk_score": 0.62,
        "risk_level": "MEDIUM",
        "symptoms": {
            "bleeding": False, "fever": False, "dizziness": False,
            "abdominal_pain": True, "headache": True, "vomiting": False, "swelling": True, "fatigue": False
        },
        "alert_priority": "MEDIUM"
    },
    {
        "phone": "0912666666",
        "name": "Lý Thị Nhân",
        "age": 24,
        "weeks_pregnant": 26,
        "previous_complications": False,
        "distance_to_clinic": 3.0,
        "current_risk_score": 0.58,
        "risk_level": "MEDIUM",
        "symptoms": {
            "bleeding": False, "fever": False, "dizziness": False,
            "abdominal_pain": False, "headache": True, "vomiting": False, "swelling": False, "fatigue": True
        },
        "alert_priority": "MEDIUM"
    },
    {
        "phone": "0912777777",
        "name": "Phan Thị Duyên",
        "age": 27,
        "weeks_pregnant": 36,
        "previous_complications": False,
        "distance_to_clinic": 20.0,
        "current_risk_score": 0.88,
        "risk_level": "HIGH",
        "symptoms": {
            "bleeding": True, "fever": False, "dizziness": True,
            "abdominal_pain": True, "headache": False, "vomiting": True, "swelling": True, "fatigue": False
        },
        "alert_priority": "URGENT"
    },
    {
        "phone": "0912888888",
        "name": "Ngô Thị Bình",
        "age": 29,
        "weeks_pregnant": 29,
        "previous_complications": False,
        "distance_to_clinic": 7.0,
        "current_risk_score": 0.55,
        "risk_level": "MEDIUM",
        "symptoms": {
            "bleeding": False, "fever": False, "dizziness": False,
            "abdominal_pain": False, "headache": False, "vomiting": False, "swelling": False, "fatigue": True
        },
        "alert_priority": "MEDIUM"
    },
    {
        "phone": "0912999999",
        "name": "Tô Thị Liên",
        "age": 32,
        "weeks_pregnant": 35,
        "previous_complications": True,
        "distance_to_clinic": 18.0,
        "current_risk_score": 0.78,
        "risk_level": "HIGH",
        "symptoms": {
            "bleeding": False, "fever": True, "dizziness": True,
            "abdominal_pain": True, "headache": True, "vomiting": False, "swelling": True, "fatigue": True
        },
        "alert_priority": "HIGH"
    },
    {
        "phone": "0913000000",
        "name": "Võ Thị Hạnh",
        "age": 25,
        "weeks_pregnant": 27,
        "previous_complications": False,
        "distance_to_clinic": 4.5,
        "current_risk_score": 0.52,
        "risk_level": "MEDIUM",
        "symptoms": {
            "bleeding": False, "fever": False, "dizziness": False,
            "abdominal_pain": False, "headache": False, "vomiting": True, "swelling": False, "fatigue": False
        },
        "alert_priority": "MEDIUM"
    }
]

print(f"Adding {len(test_mothers)} diverse test mothers...")

for mother_data in test_mothers:
    symptoms_data = mother_data.pop("symptoms")
    alert_priority = mother_data.pop("alert_priority")
    
    # Check if mother already exists
    existing = db.query(Mother).filter(Mother.phone == mother_data["phone"]).first()
    
    if existing:
        # Update existing mother
        for key, value in mother_data.items():
            setattr(existing, key, value)
        db.commit()
        mother = existing
    else:
        # Create new mother
        mother = Mother(**mother_data)
        db.add(mother)
        db.commit()
        db.refresh(mother)
    
    # Update/create symptoms
    symptom = db.query(Symptom).filter(Symptom.mother_id == mother.id).first()
    symptom_names = [k for k, v in symptoms_data.items() if v]
    raw_msg = f"Symptoms reported: {', '.join(symptom_names)}" if symptom_names else "No symptoms"
    
    if symptom:
        for key, value in symptoms_data.items():
            setattr(symptom, key, value)
        symptom.raw_message = raw_msg
    else:
        symptom = Symptom(
            mother_id=mother.id,
            raw_message=raw_msg,
            extraction_confidence=0.95,
            **symptoms_data
        )
        db.add(symptom)
    db.commit()
    
    # Update/create alert
    alert = db.query(Alert).filter(Alert.mother_id == mother.id, Alert.status == "OPEN").first()
    if alert:
        alert.risk_score = mother_data["current_risk_score"]
        alert.risk_level = mother_data["risk_level"]
        alert.priority = alert_priority
    else:
        alert = Alert(
            mother_id=mother.id,
            risk_score=mother_data["current_risk_score"],
            risk_level=mother_data["risk_level"],
            priority=alert_priority,
            status="OPEN",
            description=f"Risk assessment for {mother.name} with {len(symptom_names)} symptoms"
        )
        db.add(alert)
    db.commit()
    
    status_icon = "🔴" if alert_priority == "URGENT" else ("🟠" if alert_priority == "HIGH" else "🟡")
    print(f"{status_icon} {mother.name} - Risk: {mother.current_risk_score:.0%} - Priority: {alert_priority}")

db.close()
print(f"\n✓ Test data updated successfully! Total mothers: {len(test_mothers)}")
