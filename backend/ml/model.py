import os
import joblib

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, 'model.pkl')
SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.pkl')

model = None
scaler = None

def load_model():
    global model, scaler
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        print("Model loaded successfully.")
    else:
        print("Model not found! Run data_generator.py first.")

def predict_fraud_probability(amount_deviation: float, rule_score: int, velocity_1h: int) -> float:
    """Returns probability of fraud (0.0 to 1.0)"""
    if model is None or scaler is None:
        # Fallback if no model
        return 0.0

    X = [[amount_deviation, rule_score, velocity_1h]]
    X_scaled = scaler.transform(X)
    
    prob = model.predict_proba(X_scaled)[0][1] # Probability of class 1 (fraud)
    return round(prob, 4)
