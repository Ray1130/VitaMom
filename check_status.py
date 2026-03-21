#!/usr/bin/env python
"""Check alert statuses"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database.db import SessionLocal
from backend.database import models

session = SessionLocal()

# Get all unique statuses
alerts = session.query(models.Alert).all()
statuses = set()
for a in alerts:
    statuses.add(a.status)

print(f"Unique statuses: {statuses}")

# Show first few alerts
for a in alerts[:5]:
    print(f"Alert {a.id}: status='{a.status}', risk_level='{a.risk_level}'")

session.close()
