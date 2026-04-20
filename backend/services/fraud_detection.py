import json
from ..ml.rules import evaluate_rules
from ..ml.model import predict_fraud_probability

def perform_fraud_check(transaction: dict, redis_client) -> dict:
    user_id = transaction["user_id"]
    
    # 1. Fetch user history from Redis (Feature Store)
    # Default structures
    user_history = {
        "recent_devices": set(),
        "recent_locations": set(),
        "recent_beneficiaries": set(),
        "avg_transaction_amount": 0.0,
        "velocity_1h": 0
    }
    
    # Attempt to load from Redis
    try:
        redis_data = redis_client.get(f"user:{user_id}:features")
        if redis_data:
            data = json.loads(redis_data)
            user_history["recent_devices"] = set(data.get("devices", []))
            user_history["recent_locations"] = set(data.get("locations", []))
            user_history["recent_beneficiaries"] = set(data.get("beneficiaries", []))
            user_history["avg_transaction_amount"] = data.get("avg_amount", 0.0)
            user_history["velocity_1h"] = data.get("velocity_1h", 0)
    except Exception as e:
        print(f"Redis error: {e}")

    # 2. Evaluate Rules
    rule_score, fraud_types, reasons, explanations = evaluate_rules(user_history, transaction)

    # 3. Prepare ML Input features
    avg_tx = user_history.get("avg_transaction_amount", 0.0)
    tx_amt = transaction["amount"]
    amount_deviation = tx_amt / avg_tx if avg_tx > 0 else 1.0
    velocity = user_history.get("velocity_1h", 0)

    # 4. ML Prediction
    ml_prob = predict_fraud_probability(amount_deviation, rule_score, velocity)
    ml_score = round(ml_prob * 100) # Convert 0-1 to 0-100 scale
    
    # Explain ML contribution
    explanations.append({"factor": "ml_prediction", "impact": f"Risk probability: {ml_score}%"})

    # 5. Combine Scores
    final_score = (0.6 * rule_score) + (0.4 * ml_score)
    final_score = min(round(final_score, 1), 100.0)

    # 6. Interpret action
    if final_score <= 40:
        recommended_action = "ALLOW"
        risk_level = "LOW"
    elif final_score <= 70:
        recommended_action = "WARN"
        risk_level = "MEDIUM"
    else:
        recommended_action = "BLOCK"
        risk_level = "HIGH"

    # 7. Optionally Update Redis features async (simulated via background task later)
    # Return formatted response ready for the schema
    return {
        "transaction_id": transaction["transaction_id"],
        "risk_score": final_score,
        "risk_level": risk_level,
        "fraud_type": fraud_types,
        "reasons": reasons,
        "explanations": explanations,
        "recommended_action": recommended_action
    }
