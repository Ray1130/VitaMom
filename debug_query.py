#!/usr/bin/env python
"""Debug alert query"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database.db import SessionLocal
from backend.database import models

session = SessionLocal()

# Test the join query that the API uses
print("Testing join query...")
alerts = session.query(models.Alert).join(models.Mother).all()
print(f"Join query returned: {len(alerts)} alerts")

# Test without join
print("\nTesting query without join...")
alerts_no_join = session.query(models.Alert).all()
print(f"No-join query returned: {len(alerts_no_join)} alerts")

# Check relationships
if alerts_no_join:
    a = alerts_no_join[0]
    print(f"\nFirst alert: id={a.id}, mother_id={a.mother_id}")
    
    # Try to access mother
    mother = session.query(models.Mother).filter(models.Mother.id == a.mother_id).first()
    print(f"Mother query: {mother.name if mother else 'NOT FOUND'}")

session.close()
