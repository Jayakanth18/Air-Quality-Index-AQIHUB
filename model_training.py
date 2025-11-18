import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib

# --- 1. Load Data ---
print("Loading data...")
# We use our simple 'data.csv' file for this example.
try:
    df = pd.read_csv('data.csv')
except FileNotFoundError:
    print("Error: data.csv not found. Make sure it's in the same directory.")
    exit()

# --- 2. Define Features (X) and Target (y) ---
# The features are our inputs (the pollutants)
features = ['pm25', 'pm10', 'no2', 'o3', 'so2', 'co']
# The target is what we want to predict (AQI)
target = 'aqi'

X = df[features]
y = df[target]

# --- 3. Split Data for Training and Testing ---
# This isn't strictly necessary for this simple example,
# but it's standard practice for real-world models.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print("Data split for training...")

# --- 4. Train the Random Forest Model ---
print("Training Random Forest model...")
# We initialize the model. n_estimators=100 means it uses 100 "trees".
# random_state=42 ensures we get the same result every time we run it.
model = RandomForestRegressor(n_estimators=100, random_state=42)

# We "fit" (train) the model on our training data
model.fit(X_train, y_train)
print("Model training complete.")

# --- 5. Save the Model to a File ---
# We use joblib.dump to save our trained model to a file named 'aqi_model.pkl'.
# Our Flask app will load this file later.
joblib.dump(model, 'aqi_model.pkl')
print("Model saved as 'aqi_model.pkl'")