#!/usr/bin/env python
"""Check both database files"""
import sqlite3

FILES = [
    'd:\\VitaMom\\momcare.db',
    'd:\\VitaMom\\backend\\momcare.db'
]

for fpath in FILES:
    try:
        conn = sqlite3.connect(fpath)
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM alerts')
        count = cursor.fetchone()[0]
        print(f"{fpath}: {count} alerts")
        conn.close()
    except Exception as e:
        print(f"{fpath}: ERROR - {e}")
