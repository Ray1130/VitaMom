#!/usr/bin/env python
"""Test the exact query from the API"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database.db import SessionLocal
from backend.database import models

db = SessionLocal()

print("Testing simple query...")
alerts = db.query(models.Alert).all()
print(f"Alert.query().all() returned: {len(alerts)}")

print("\nTesting with order by...")
alerts = db.query(models.Alert).order_by(models.Alert.created_at.desc()).all()
print(f"Alert.query().order_by().all() returned: {len(alerts)}")

print("\nTesting with limit/offset...")
alerts = db.query(models.Alert).order_by(models.Alert.created_at.desc()).offset(0).limit(100).all()
print(f"Alert.query().with_offset_limit().all() returned: {len(alerts)}")

# Also test raw engine
print("\nTesting with raw connection...")
import sqlite3
conn = sqlite3.connect('./momcare.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM alerts')
count = cursor.fetchone()[0]
print(f"Raw SQL count: {count}")
conn.close()

db.close()
