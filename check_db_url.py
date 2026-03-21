#!/usr/bin/env python
"""Check which database the API is using"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.database.db import SQLALCHEMY_DATABASE_URL, engine
import os

print(f"Database URL: {SQLALCHEMY_DATABASE_URL}")
print(f"Current working directory: {os.getcwd()}")
print(f"engine URL: {engine.url}")
print(f"File exists at ./momcare.db: {Path('./momcare.db').exists()}")
print(f"File size: {Path('./momcare.db').stat().st_size if Path('./momcare.db').exists() else 'N/A'}")

# List database files
import glob
db_files = glob.glob('**/*.db', recursive=True)
print(f"Database files found: {db_files}")
