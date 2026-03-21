#!/usr/bin/env python
"""Check database contents"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database.db import SessionLocal
from backend.database import models

session = SessionLocal()

alerts = session.query(models.Alert).all()
print(f'Total alerts: {len(alerts)}')
for a in alerts[:3]:
    print(f'  - {a.id}: {a.risk_score} ({a.status})')

mothers = session.query(models.Mother).all()
print(f'Total mothers: {len(mothers)}')

symptoms = session.query(models.Symptom).all()
print(f'Total symptoms: {len(symptoms)}')

session.close()
