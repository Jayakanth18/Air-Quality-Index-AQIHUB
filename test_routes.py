from app import app

def run():
    with app.test_client() as client:
        # Health check
        r = client.get('/health')
        print('GET /health:', r.status_code, r.get_json())

        # Frontend route
        r = client.get('/')
        print('GET / -> status:', r.status_code, '| length:', len(r.data))

        # Visualization data
        r = client.get('/api/visual-data')
        print('GET /api/visual-data:', r.status_code, r.get_json())

        # Prediction (happy path)
        payload = {
            'pm25': 15.5,
            'pm10': 25.2,
            'no2': 18.3,
            'o3': 30.1,
            'so2': 3.5,
            'co2': 0.4
        }
        r = client.post('/api/predict', json=payload)
        print('POST /api/predict:', r.status_code, r.get_json())

if __name__ == '__main__':
    run()
