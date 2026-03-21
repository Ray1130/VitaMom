#!/usr/bin/env python
"""Test the get_alerts function locally"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database.db import SessionLocal
from backend.database import models

session = SessionLocal()

# Simulate the query from get_alerts
query = session.query(models.Alert).join(models.Mother)

# No filters, so this should work
alerts = query.order_by(
    models.Alert.created_at.desc()
).offset(0).limit(100).all()

print(f"Found {len(alerts)} alerts")

# Now simulate the response building logic
response = []
for alert in alerts:
    mother = session.query(models.Mother).filter(
        models.Mother.id == alert.mother_id
    ).first()
    
    # Get latest symptoms for this mother
    symptoms_list = []
    if mother:
        symptoms = session.query(models.Symptom).filter(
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
            "created_at": alert.created_at,
            "resolved_at": alert.resolved_at
        })

print(f"Response built with {len(response)} items")
if response:
    print(f"First item: {response[0]}")

session.close()
