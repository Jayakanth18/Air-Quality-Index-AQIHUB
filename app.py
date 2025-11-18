import os
import math
import numpy as np
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import joblib
import requests

# --- 1. Initialize Flask App ---
app = Flask(__name__)
# CORS (Cross-Origin Resource Sharing) is crucial.
# It allows our frontend (on a different "origin") to make API calls to this backend.
CORS(app)

# --- 2. Load the Trained Model ---
# We load the 'aqi_model.pkl' file we created with our training script.
try:
    model = joblib.load('aqi_model.pkl')
    print("Model loaded successfully.")
except FileNotFoundError:
    print("Error: 'aqi_model.pkl' not found. Please run 'model_training.py' first.")
    model = None

# --- 3. Helper Function for AQI Details ---
# This logic is copied directly from your frontend's JavaScript mock
# to ensure the backend provides the same categories and advice.
def get_aqi_details(aqi):
    """Returns category, advice, and color class based on AQI value."""
    aqi = int(aqi)
    if aqi <= 50:
        category = "Good"
        advice = "Air quality is excellent. Enjoy outdoor activities!"
        colorClass = "bg-green-100 text-green-800"
    elif aqi <= 100:
        category = "Moderate"
        advice = "Air quality is acceptable. Unusually sensitive individuals may experience symptoms."
        colorClass = "bg-yellow-100 text-yellow-800"
    elif aqi <= 150:
        category = "Unhealthy for Sensitive Groups"
        advice = "Sensitive groups may experience health effects. Limit prolonged outdoor exertion."
        colorClass = "bg-orange-100 text-orange-800"
    elif aqi <= 200:
        category = "Unhealthy"
        advice = "Everyone may begin to experience health effects. Limit outdoor activity."
        colorClass = "bg-red-100 text-red-800"
    elif aqi <= 300:
        category = "Very Unhealthy"
        advice = "Health alert: everyone may experience more serious health effects. Avoid outdoor activity."
        colorClass = "bg-purple-100 text-purple-800"
    else:
        category = "Hazardous"
        advice = "Health warning of emergency conditions. The entire population is likely to be affected."
        colorClass = "bg-fuchsia-800 text-white"
    
    return category, advice, colorClass


# --- 3b. AQI computation helpers (US EPA breakpoints) ---
def _aqi_from_breakpoints(c, breakpoints):
    for c_lo, c_hi, i_lo, i_hi in breakpoints:
        if c_lo <= c <= c_hi:
            return round((i_hi - i_lo) / (c_hi - c_lo) * (c - c_lo) + i_lo)
    return None


def compute_aqi_pm25(ugm3):
    # Truncate to 0.1 as per EPA guidance
    c = math.floor(ugm3 * 10) / 10.0
    # Breakpoints: (C_lo, C_hi, I_lo, I_hi)
    bps = [
        (0.0, 12.0, 0, 50),
        (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150),
        (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300),
        (250.5, 350.4, 301, 400),
        (350.5, 500.4, 401, 500),
    ]
    return _aqi_from_breakpoints(c, bps)


def compute_aqi_pm10(ugm3):
    # Round to nearest integer per EPA guidance
    c = round(ugm3)
    bps = [
        (0, 54, 0, 50),
        (55, 154, 51, 100),
        (155, 254, 101, 150),
        (255, 354, 151, 200),
        (355, 424, 201, 300),
        (425, 504, 301, 400),
        (505, 604, 401, 500),
    ]
    return _aqi_from_breakpoints(c, bps)

# --- 4. Define the Prediction API Endpoint ---
@app.route('/api/predict', methods=['POST'])
def predict_aqi():
    if model is None:
        return jsonify({"error": "Model not loaded. Please check server logs."}), 500

    try:
        # Get the JSON data sent from the frontend
        data = request.get_json()
        
        # NOTE: The form ID is 'co2', but our model was trained on 'co'.
        # We will map 'co2' from the form to 'co' for the model.
        
        # Create a list of the features in the *exact order* the model expects
        input_features = [
            data['pm25'],
            data['pm10'],
            data['no2'],
            data['o3'],
            data['so2'],
            data['co2'] # This maps to the 'co' column in our CSV
        ]
        
        # Convert the list to a 2D NumPy array.
        # The model's .predict() method expects a 2D array (a "list of lists" or "list of predictions").
        features_array = np.array([input_features])
        
        # --- Make the Prediction ---
        raw_prediction = model.predict(features_array)
        
        # The prediction is an array (e.g., [142.5]), so we get the first item [0]
        # We round it and convert to an integer
        aqi_prediction = int(round(raw_prediction[0]))
        
        # Get the category, advice, etc. using our helper function
        category, advice, colorClass = get_aqi_details(aqi_prediction)
        
        # Return the complete data as a JSON response
        return jsonify({
            'aqi': aqi_prediction,
            'category': category,
            'advice': advice,
            'colorClass': colorClass
        })

    except Exception as e:
        # If anything goes wrong, send a detailed error back to the frontend
        print(f"Error during prediction: {e}")
        return jsonify({"error": str(e)}), 400

# --- 5. Define the Visualization API Endpoint ---
@app.route('/api/visual-data', methods=['GET'])
def get_visual_data():
    """
    This is a MOCK endpoint for the visualization chart.
    In a real app, you would query a database here.
    """
    mock_data = {
        "labels": ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
        "datasets": [
            { 
                "label": 'PM2.5', 
                "data": [55, 60, 45, 70, 80, 75, 65], 
                "borderColor": 'rgb(239, 68, 68)', 
                "backgroundColor": 'rgba(239, 68, 68, 0.1)',
                "fill": True,
                "tension": 0.3 
            },
            { 
                "label": 'PM10', 
                "data": [80, 85, 70, 90, 100, 95, 85], 
                "borderColor": 'rgb(59, 130, 246)', 
                "backgroundColor": 'rgba(59, 130, 246, 0.1)',
                "fill": True,
                "tension": 0.3 
            },
            { 
                "label": 'O3', 
                "data": [30, 32, 28, 40, 45, 42, 38], 
                "borderColor": 'rgb(34, 197, 94)', 
                "backgroundColor": 'rgba(34, 197, 94, 0.1)',
                "fill": True,
                "tension": 0.3 
            }
        ]
    }
    return jsonify(mock_data)


@app.route('/health', methods=['GET'])
def health():
    """Simple health endpoint to verify the server is running."""
    return jsonify({"status": "ok"})


@app.route('/api/aqi/by-city', methods=['GET'])
def aqi_by_city():
    """
    Returns an approximate AQI for a given city using Open-Meteo
    (free, no API key). We first geocode the city to lat/lon, then
    fetch hourly air quality (pm2_5, pm10) and compute EPA AQI.

    Query params:
      - city (required): city name
      - country (optional): 2-letter ISO country code to disambiguate

    Response JSON keys:
      city, country, measurements: {pm25, pm10}, pollutant_aqi: {pm25, pm10},
      aqi, category, advice, colorClass, source
    """
    city = request.args.get('city', '').strip()
    country = request.args.get('country', '').strip().upper()
    if not city:
        return jsonify({"error": "Missing required query parameter 'city'"}), 400

    # 1) Geocode city -> lat/lon via Open-Meteo Geocoding API
    geo_url = 'https://geocoding-api.open-meteo.com/v1/search'
    geo_params = {
        'name': city,
        'count': 5,
        'language': 'en',
        'format': 'json',
    }
    try:
        gr = requests.get(geo_url, params=geo_params, timeout=6)
        gr.raise_for_status()
        gdata = gr.json()
    except Exception as e:
        return jsonify({"error": f"Failed to geocode city: {e}"}), 502

    results = gdata.get('results') or []
    if country:
        # Prefer entries matching provided country code
        results = [r for r in results if (r.get('country_code') or '').upper() == country] or results
    if not results:
        return jsonify({"error": "No geocoding results for the requested city."}), 404

    top = results[0]
    lat = top.get('latitude')
    lon = top.get('longitude')
    city_name = top.get('name') or city
    country_code = (top.get('country_code') or country or '').upper()

    if lat is None or lon is None:
        return jsonify({"error": "Geocoding did not return coordinates."}), 502

    # 2) Air quality (hourly pm2_5, pm10) via Open-Meteo Air Quality API
    aq_url = 'https://air-quality-api.open-meteo.com/v1/air-quality'
    aq_params = {
        'latitude': lat,
        'longitude': lon,
        'hourly': 'pm2_5,pm10',
        'timezone': 'auto',
    }
    try:
        ar = requests.get(aq_url, params=aq_params, timeout=8)
        ar.raise_for_status()
        adata = ar.json()
    except Exception as e:
        return jsonify({"error": f"Failed to retrieve air quality: {e}"}), 502

    hourly = (adata or {}).get('hourly') or {}
    pm25_series = hourly.get('pm2_5') or []
    pm10_series = hourly.get('pm10') or []
    # Take the last non-null values if available
    def last_value(series):
        for v in reversed(series):
            if v is not None:
                try:
                    return float(v)
                except Exception:
                    pass
        return None

    pm25 = last_value(pm25_series)
    pm10 = last_value(pm10_series)

    if pm25 is None and pm10 is None:
        return jsonify({"error": "No PM2.5/PM10 measurements available for this location."}), 404

    measurements = {}
    pollutant_aqi = {}
    aqi_candidates = []

    if pm25 is not None:
        measurements['pm25'] = pm25
        a = compute_aqi_pm25(pm25)
        if a is not None:
            pollutant_aqi['pm25'] = a
            aqi_candidates.append(a)
    if pm10 is not None:
        measurements['pm10'] = pm10
        a = compute_aqi_pm10(pm10)
        if a is not None:
            pollutant_aqi['pm10'] = a
            aqi_candidates.append(a)

    if not aqi_candidates:
        return jsonify({"error": "Unable to compute AQI from available data."}), 404

    overall_aqi = max(aqi_candidates)
    category, advice, colorClass = get_aqi_details(overall_aqi)

    return jsonify({
        'city': city_name,
        'country': country_code,
        'measurements': measurements,
        'pollutant_aqi': pollutant_aqi,
        'aqi': overall_aqi,
        'category': category,
        'advice': advice,
        'colorClass': colorClass,
        'source': 'Open-Meteo',
    })


@app.route('/', methods=['GET'])
def index():
    """Serve the frontend file so the app can be used under one origin."""
    return send_from_directory('.', 'aqi_frontend.html')

# --- 6. Run the Flask App ---
if __name__ == '__main__':
    # Allow configuring host/port/debug via environment variables for
    # easier local debugging and to avoid the reloader interfering with
    # network testing in some environments.
    host = os.getenv('AQI_HOST', '127.0.0.1')
    port = int(os.getenv('AQI_PORT', '5000'))
    debug = os.getenv('AQI_DEBUG', 'False').lower() in ('1', 'true', 'yes')

    # When debugging locally, avoid the reloader to keep a single process
    # that binds to the port predictably.
    app.run(host=host, port=port, debug=debug, use_reloader=False)