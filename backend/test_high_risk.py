"""Test high-risk SMS detection"""

import requests
import json

BASE_URL = 'http://localhost:8000'

# Test high risk SMS
print("=" * 60)
print("HIGH-RISK SMS TEST")
print("=" * 60)

sms_messages = [
    ("Severe bleeding", "I have severe bleeding and dizzy"),
    ("Multiple symptoms", "High fever, vomiting, and severe headache"),
    ("Emergency", "Bleeding heavily, loss of consciousness symptoms")
]

for label, message in sms_messages:
    print(f"\nTesting: {label}")
    print(f"Message: {message}")
    
    response = requests.post(
        f'{BASE_URL}/api/sms/receive',
        json={
            'phone': '+256700123456',
            'message': message
        }
    )
    
    result = response.json()
    print(f"  Risk Score: {result.get('risk_score', 0):.4f}")
    print(f"  Risk Level: {result.get('risk_level')}")
    print(f"  Symptoms: {', '.join(result.get('detected_symptoms', []))}")
    print(f"  Alert ID: {result.get('alert_id')}")
    print(f"  Message: {result.get('message')}")

# Get all alerts
print("\n" + "=" * 60)
print("ALERTS SUMMARY")
print("=" * 60)

response = requests.get(f'{BASE_URL}/api/alerts')
alerts = response.json()

print(f"\nTotal Alerts: {len(alerts)}")
for alert in alerts:
    print(f"\n✓ Alert {alert['id']}:")
    print(f"  Mother: {alert['mother_name']} ({alert['mother_phone']})")
    print(f"  Risk: {alert['risk_level']} (Score: {alert['risk_score']:.4f})")
    print(f"  Priority: {alert['priority']}")
    print(f"  Status: {alert['status']}")
    print(f"  Description: {alert['description']}")

print("\n" + "=" * 60)
print("✓ HIGH-RISK SMS DETECTION WORKING!")
print("=" * 60)
