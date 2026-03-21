import requests

# Test explanation API with diverse symptoms
test_cases = [
    {"name": "High risk (bleeding + fever + dizziness)", "data": {"bleeding": 1, "fever": 1, "dizziness": 1, "abdominal_pain": 0, "headache": 0, "vomiting": 0, "swelling": 0, "fatigue": 0}},
    {"name": "Medium risk (headache + fatigue)", "data": {"bleeding": 0, "fever": 0, "dizziness": 0, "abdominal_pain": 0, "headache": 1, "vomiting": 0, "swelling": 0, "fatigue": 1}},
    {"name": "Low risk (no symptoms)", "data": {"bleeding": 0, "fever": 0, "dizziness": 0, "abdominal_pain": 0, "headache": 0, "vomiting": 0, "swelling": 0, "fatigue": 0}},
]

for test in test_cases:
    print(f"\n🧪 Testing: {test['name']}")
    response = requests.post('http://localhost:8000/api/explainability/explain', json=test['data'])
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        if 'prediction' in data:
            print(f"✓ Risk score: {data['prediction']['risk_score']:.2f}")
            print(f"✓ Risk level: {data['prediction']['risk_level']}")
        else:
            print(f"⚠ Incomplete response: {list(data.keys())}")
    else:
        print(f"✗ Error: {response.status_code}")
        print(f"  Response: {response.text[:200]}")
