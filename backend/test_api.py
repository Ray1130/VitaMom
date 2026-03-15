"""
Test API endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")
    return response.status_code == 200

def test_register_mother():
    """Test mother registration"""
    print("Testing mother registration...")
    
    # Register first mother
    mother_data = {
        "phone": "+256700123456",
        "name": "Amooti Nakaweesi",
        "age": 28,
        "weeks_pregnant": 24,
        "previous_complications": False,
        "distance_to_clinic": 5.5
    }
    
    response = requests.post(
        f"{BASE_URL}/api/mothers/register",
        json=mother_data
    )
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, default=str, indent=2)}\n")
    
    # If already registered or registered now, get the mother
    if response.status_code == 400:
        # Already registered, fetch it
        response = requests.get(f"{BASE_URL}/api/mothers?skip=0&limit=1")
        if response.status_code == 200 and len(response.json()) > 0:
            return response.json()[0]["id"]
    elif response.status_code == 200:
        return result["id"]
    
    return None

def test_get_mother(mother_id):
    """Test getting mother details"""
    print(f"Testing get mother {mother_id}...")
    response = requests.get(f"{BASE_URL}/api/mothers/{mother_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), default=str, indent=2)}\n")
    return response.status_code == 200

def test_send_sms(phone, message):
    """Test SMS receiving and NLP processing"""
    print(f"Testing SMS processing for {phone}...")
    
    sms_data = {
        "phone": phone,
        "message": message
    }
    
    response = requests.post(
        f"{BASE_URL}/api/sms/receive",
        json=sms_data
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), default=str, indent=2)}\n")
    return response.status_code == 200

def test_get_alerts():
    """Test getting alerts"""
    print("Testing get alerts...")
    response = requests.get(f"{BASE_URL}/api/alerts")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), default=str, indent=2)}\n")
    return response.status_code == 200

def main():
    print("=" * 60)
    print("MOMCARE API TEST SUITE")
    print("=" * 60 + "\n")
    
    # Test 1: Health check
    test_health()
    
    # Test 2: Register mother
    mother_id = test_register_mother()
    if not mother_id:
        print("❌ Failed to register mother")
        return
    
    # Test 3: Get mother
    test_get_mother(mother_id)
    
    # Test 4: SMS with symptoms
    sms_messages = [
        "I have severe bleeding and dizziness for 2 days",
        "High fever and headache since yesterday",
        "Vomiting all day, abdominal pain"
    ]
    
    for msg in sms_messages:
        test_send_sms("+256700123456", msg)
    
    # Test 5: Get alerts
    test_get_alerts()
    
    print("=" * 60)
    print("✓ All tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
