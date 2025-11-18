from app import app

payload = {
    'pm25': 15.5,
    'pm10': 25.2,
    'no2': 18.3,
    'o3': 30.1,
    'so2': 3.5,
    'co2': 0.4
}

with app.test_client() as client:
    resp = client.post('/api/predict', json=payload)
    print('Status code:', resp.status_code)
    try:
        print('JSON:', resp.get_json())
    except Exception as e:
        print('Failed to parse JSON:', e)
