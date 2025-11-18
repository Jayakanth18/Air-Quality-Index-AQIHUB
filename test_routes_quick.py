from app import app

client = app.test_client()

h = client.get('/health')
print('health:', h.status_code, h.get_json())

v = client.get('/api/visual-data')
try:
    data = v.get_json()
    print('visual:', v.status_code, list(data.keys()))
except Exception as e:
    print('visual:', v.status_code, 'non-JSON', e)

try:
    c = client.get('/api/aqi/by-city?city=Delhi&country=IN')
    if c.is_json:
        print('by-city:', c.status_code, c.get_json())
    else:
        print('by-city:', c.status_code, c.data[:200])
except Exception as e:
    print('by-city exception:', e)
