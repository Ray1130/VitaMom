import requests
response = requests.get('http://localhost:8000/api/mothers/1/symptoms')
print('Status:', response.status_code)
if response.status_code == 200:
    data = response.json()
    if data:
        print('Symptoms found:', data[0].keys())
        print('Sample:', data[0]['bleeding'], data[0]['fever'], data[0]['abdominal_pain'])
    else:
        print('No symptoms returned')
else:
    print('Error:', response.text)
