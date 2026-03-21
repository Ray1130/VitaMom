"""
Add test alert data to the database
"""
from backend.database.db import SessionLocal
from backend.database.models import Mother, Symptom, Alert
from datetime import datetime

db = SessionLocal()

# Create test mothers with alerts
test_mothers = [
    {
        "phone": "0912345678",
        "name": "Nguyễn Thị A",
        "age": 25,
        "weeks_pregnant": 28,
        "previous_complications": False,
        "distance_to_clinic": 5.0,
        "current_risk_score": 0.85,
        "risk_level": "HIGH",
        "symptoms": {
            "bleeding": True,
            "fever": True,
            "dizziness": True,
            "abdominal_pain": False,
            "headache": False,
            "vomiting": False,
            "swelling": False,
            "fatigue": False
        },
        "alert_priority": "URGENT"
    },
    {
        "phone": "0987654321",
        "name": "Trần Thị B",
        "age": 30,
        "weeks_pregnant": 35,
        "previous_complications": True,
        "distance_to_clinic": 12.0,
        "current_risk_score": 0.72,
        "risk_level": "HIGH",
        "symptoms": {
            "bleeding": False,
            "fever": False,
            "dizziness": True,
            "abdominal_pain": True,
            "headache": True,
            "vomiting": False,
            "swelling": True,
            "fatigue": True
        },
        "alert_priority": "HIGH"
    },
    {
        "phone": "0923456789",
        "name": "Lê Thị C",
        "age": 28,
        "weeks_pregnant": 32,
        "previous_complications": False,
        "distance_to_clinic": 8.5,
        "current_risk_score": 0.65,
        "risk_level": "MEDIUM",
        "symptoms": {
            "bleeding": False,
            "fever": True,
            "dizziness": False,
            "abdominal_pain": True,
            "headache": False,
            "vomiting": True,
            "swelling": False,
            "fatigue": False
        },
        "alert_priority": "MEDIUM"
    },
    {
        "phone": "0934567890",
        "name": "Phạm Thị D",
        "age": 26,
        "weeks_pregnant": 30,
        "previous_complications": False,
        "distance_to_clinic": 3.0,
        "current_risk_score": 0.55,
        "risk_level": "MEDIUM",
        "symptoms": {
            "bleeding": False,
            "fever": False,
            "dizziness": False,
            "abdominal_pain": False,
            "headache": True,
            "vomiting": False,
            "swelling": False,
            "fatigue": True
        },
        "alert_priority": "MEDIUM"
    }
]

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
    if symptom:
        for key, value in symptoms_data.items():
            setattr(symptom, key, value)
        symptom.raw_message = f"Women reported: {', '.join([k for k, v in symptoms_data.items() if v])}"
    else:
        symptom = Symptom(
            mother_id=mother.id,
            raw_message=f"Women reported: {', '.join([k for k, v in symptoms_data.items() if v])}",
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
            description=f"Risk assessment for {mother.name} with {sum(1 for v in symptoms_data.values() if v)} symptoms"
        )
        db.add(alert)
    db.commit()
    
    print(f"✓ {mother.name} - Risk: {mother.current_risk_score} - Alert: {alert_priority}")

db.close()
print(f"\n✓ Test data added successfully!")
