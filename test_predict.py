import json
import urllib.request

url = 'http://127.0.0.1:5000/api/predict'
data = {
    'pm25': 15.5,
    'pm10': 25.2,
    'no2': 18.3,
    'o3': 30.1,
    'so2': 3.5,
    'co2': 0.4
}

req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'),
                             headers={'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = resp.read().decode('utf-8')
        print('Response:', body)
except Exception as e:
    print('Request failed:', e)
