import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, 'model.pkl')
SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.pkl')

def generate_and_train():
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        print("Model already exists. Skipping training.")
        return

    print("Generating synthetic data for FraudShield AI...")
    np.random.seed(42)
    n_samples = 10000

    # Features:
    # 1. amount_deviation: Ratio of transaction amount to average amount
    # 2. rule_score: The heuristic base score (which correlates with fraud)
    # 3. velocity_1h: Number of transactions in the last hour
    amount_deviation = np.random.lognormal(mean=0, sigma=0.5, size=n_samples)
    rule_score = np.random.randint(0, 80, size=n_samples)
    velocity_1h = np.random.poisson(lam=1.5, size=n_samples)

    # Label generation based on a hidden logic + noise
    # Higher amount deviation, high rule score, and high velocity increase risk of fraud
    z = -4.0 + (amount_deviation * 0.8) + (rule_score * 0.05) + (velocity_1h * 0.5)
    prob = 1 / (1 + np.exp(-z))
    
    # 1 if fraud, 0 if legit
    y = np.random.binomial(1, prob)

    df = pd.DataFrame({
        'amount_deviation': amount_deviation,
        'rule_score': rule_score,
        'velocity_1h': velocity_1h,
        'is_fraud': y
    })

    X = df[['amount_deviation', 'rule_score', 'velocity_1h']]
    y = df['is_fraud']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    
    print("Training Logistic Regression model...")
    model = LogisticRegression(class_weight='balanced')
    model.fit(X_train_scaled, y_train)

    train_score = model.score(X_train_scaled, y_train)
    print(f"Training Accuracy: {train_score:.2f}")

    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    generate_and_train()
