# AQI Prediction Hub

This project contains a small example to predict Air Quality Index (AQI) from pollutant measurements.

Contents

- `app.py` — Flask backend exposing `/api/predict` and `/api/visual-data`.
- `model_training.py` — trains a RandomForest model from `data.csv` and saves `aqi_model.pkl`.
- `aqi_frontend.html` — single-file frontend (mocked API calls by default).
- `data.csv` — example dataset used for training.
- `requirements.txt` — Python dependencies.

Quick start (Windows PowerShell)

1. Create and activate a virtual environment (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Train the model (creates `aqi_model.pkl`):

```powershell
python model_training.py
```

4. Run the Flask server:

```powershell
python app.py
```

5. Test the prediction endpoint (example using Python):

```powershell
python test_predict_local.py
```

Notes & next steps

- The project includes `aqi_frontend.html` which currently uses mocked API functions in JS. If you want the frontend to call the real backend, I can update the HTML to fetch `/api/predict` and `/api/visual-data` and provide CORS-enabled requests.
- I added `test_predict.py` (network test) and `test_predict_local.py` (calls the Flask app directly using Flask's test client) to help debug.

# AQI Prediction Hub

This project contains a small example to predict Air Quality Index (AQI) from pollutant measurements.

Contents

- `app.py` — Flask backend exposing `/api/predict`, `/api/visual-data` and a `/health` endpoint.
- `model_training.py` — trains a RandomForest model from `data.csv` and saves `aqi_model.pkl`.
- `aqi_frontend.html` — single-file frontend wired to call the backend with a network fallback to a local mock.
- `data.csv` — example dataset used for training.
- `requirements.txt` — Python dependencies.

Quick start (Windows PowerShell)

1. Create and activate a virtual environment (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Train the model (creates `aqi_model.pkl`):

```powershell
python model_training.py
```

4. Run the Flask server (default binds to 127.0.0.1:5000):

```powershell
python app.py
```

You can adjust the host/port/debug with environment variables (PowerShell example):

```powershell
$env:AQI_HOST = "0.0.0.0"
$env:AQI_PORT = "5001"
$env:AQI_DEBUG = "False"
python app.py
```

5. Test the prediction endpoint (local test client – no network required):

```powershell
python test_predict_local.py
```

Optional: a network test that uses HTTP (requires the server be reachable on the loopback interface):

```powershell
python test_predict.py
```

Troubleshooting network access

- If your browser or PowerShell can't reach the running Flask server (e.g. "connection refused"), the backend code and model still work — use `test_predict_local.py` which calls the Flask app directly (no network needed).
- To check TCP reachability from PowerShell run:

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 5000
```

- If TCP connect fails, Windows Firewall or other local settings may be blocking loopback connections to the Python process. To allow the project's Python executable through the firewall (requires Administrator privileges), run:

```powershell
New-NetFirewallRule -DisplayName "Allow Python AQI Dev Server" -Direction Inbound -Program "C:\Users\Mr.WHITE\Desktop\aqi\.venv\Scripts\python.exe" -Action Allow -Profile Private,Public,Domain
```

- Alternative: bind the server to all interfaces and try a different port (example):

```powershell
$env:AQI_HOST = "0.0.0.0"
$env:AQI_PORT = "5001"
python app.py
```

Then visit `http://127.0.0.1:5001/health` or update the frontend `BACKEND_URL` to point at `http://127.0.0.1:5001`.

What I changed for you

- Wired `aqi_frontend.html` to call the backend endpoints first (short timeout) and fall back to the embedded mock logic if the network call fails.
- Made `app.py` configurable via `AQI_HOST`, `AQI_PORT`, `AQI_DEBUG` environment variables and added a `/health` endpoint to aid diagnostics.

Next steps I can help with

- Add a small PowerShell helper script to automate creating the venv, installing deps, training, and starting the server.
- Update the frontend to be served by a lightweight static file server so relative paths work and avoid CORS issues when opening the HTML file directly.
- Diagnose & fix the network/firewall issue further if you want me to guide step-by-step or provide exact admin commands.

If you'd like me to proceed with any of the next steps, tell me which one and I'll implement it.
