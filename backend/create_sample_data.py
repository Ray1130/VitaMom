"""
Script to populate sample data for testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.db import SessionLocal, init_db
from database.models import Mother, Symptom, Alert
from datetime import datetime

def create_sample_data():
    """Create sample mothers, symptoms, and alerts for testing"""

    db = SessionLocal()
    try:
        # Create sample mothers
        mothers_data = [
            {
                "phone": "+1234567890",
                "name": "Maria Garcia",
                "age": 28,
                "weeks_pregnant": 32,
                "previous_complications": False,
                "distance_to_clinic": 5.2,
                "current_risk_score": 0.75,
                "risk_level": "HIGH"
            },
            {
                "phone": "+1234567891",
                "name": "Sarah Johnson",
                "age": 25,
                "weeks_pregnant": 28,
                "previous_complications": True,
                "distance_to_clinic": 12.8,
                "current_risk_score": 0.65,
                "risk_level": "MEDIUM"
            },
            {
                "phone": "+1234567892",
                "name": "Fatima Ahmed",
                "age": 30,
                "weeks_pregnant": 20,
                "previous_complications": False,
                "distance_to_clinic": 3.1,
                "current_risk_score": 0.45,
                "risk_level": "MEDIUM"
            },
            {
                "phone": "+1234567893",
                "name": "Priya Patel",
                "age": 26,
                "weeks_pregnant": 35,
                "previous_complications": False,
                "distance_to_clinic": 8.5,
                "current_risk_score": 0.85,
                "risk_level": "HIGH"
            }
        ]

        mothers = []
        for data in mothers_data:
            mother = Mother(**data)
            db.add(mother)
            mothers.append(mother)

        db.commit()

        # Create symptoms for each mother
        symptoms_data = [
            {
                "mother_id": 1,
                "bleeding": True,
                "dizziness": False,
                "fever": True,
                "abdominal_pain": True,
                "headache": False,
                "vomiting": False,
                "swelling": True,
                "fatigue": True,
                "raw_message": "Heavy bleeding, fever, abdominal pain, swelling in legs, very tired",
                "extraction_confidence": 0.92
            },
            {
                "mother_id": 2,
                "bleeding": False,
                "dizziness": True,
                "fever": False,
                "abdominal_pain": False,
                "headache": True,
                "vomiting": True,
                "swelling": False,
                "fatigue": True,
                "raw_message": "Feeling dizzy, bad headache, vomiting, very tired",
                "extraction_confidence": 0.88
            },
            {
                "mother_id": 3,
                "bleeding": False,
                "dizziness": False,
                "fever": False,
                "abdominal_pain": False,
                "headache": True,
                "vomiting": False,
                "swelling": False,
                "fatigue": False,
                "raw_message": "Mild headache, otherwise feeling okay",
                "extraction_confidence": 0.75
            },
            {
                "mother_id": 4,
                "bleeding": True,
                "dizziness": True,
                "fever": True,
                "abdominal_pain": True,
                "headache": True,
                "vomiting": True,
                "swelling": True,
                "fatigue": True,
                "raw_message": "Severe bleeding, high fever, intense abdominal pain, severe headache, vomiting, swelling everywhere, extreme fatigue",
                "extraction_confidence": 0.95
            }
        ]

        for data in symptoms_data:
            symptom = Symptom(**data)
            db.add(symptom)

        db.commit()

        # Create alerts for high/medium risk mothers
        alerts_data = [
            {
                "mother_id": 1,
                "risk_score": 0.75,
                "risk_level": "HIGH",
                "priority": "URGENT",
                "description": "High risk pregnancy - multiple severe symptoms including bleeding, fever, and abdominal pain. Immediate medical attention required.",
                "status": "OPEN"
            },
            {
                "mother_id": 2,
                "risk_score": 0.65,
                "risk_level": "MEDIUM",
                "priority": "HIGH",
                "description": "Medium risk pregnancy - experiencing dizziness, headache, vomiting, and fatigue. Previous complications noted.",
                "status": "OPEN"
            },
            {
                "mother_id": 3,
                "risk_score": 0.45,
                "risk_level": "MEDIUM",
                "priority": "MEDIUM",
                "description": "Medium risk pregnancy - mild headache reported. Monitor closely.",
                "status": "OPEN"
            },
            {
                "mother_id": 4,
                "risk_score": 0.85,
                "risk_level": "HIGH",
                "priority": "URGENT",
                "description": "Critical risk pregnancy - all major symptoms present. Emergency intervention needed immediately.",
                "status": "OPEN"
            }
        ]

        for data in alerts_data:
            alert = Alert(**data)
            db.add(alert)

        db.commit()

        print("✓ Sample data created successfully!")
        print(f"Created {len(mothers)} mothers, {len(symptoms_data)} symptoms, and {len(alerts_data)} alerts")

    except Exception as e:
        db.rollback()
        print(f"❌ Error creating sample data: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("Creating sample data...")
    create_sample_data()