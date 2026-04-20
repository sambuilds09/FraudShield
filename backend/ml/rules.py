def evaluate_rules(user_history: dict, transaction: dict) -> tuple:
    """
    Evaluates rule heuristics and returns:
    (rule_score, list_of_fraud_types, list_of_reasons, list_of_explanations)
    """
    score = 0
    fraud_types = []
    reasons = []
    explanations = []

    # 1. New Device Check
    # user_history might be a set of device_ids or list of device_ids
    recent_devices = user_history.get("recent_devices", set())
    if transaction["device_id"] not in recent_devices:
        score += 30
        fraud_types.append("NEW_DEVICE_ACCESS")
        reasons.append(f"Device {transaction['device_id']} has never been seen for user {transaction['user_id']}")
        explanations.append({"factor": "new_device", "impact": "+30"})

    # 2. Location Check
    recent_locations = user_history.get("recent_locations", set())
    if transaction["location"] not in recent_locations:
        score += 25
        fraud_types.append("NEW_LOCATION")
        reasons.append(f"Location {transaction['location']} is new for this user.")
        explanations.append({"factor": "new_location", "impact": "+25"})

    # 3. High amount deviation
    avg_tx = user_history.get("avg_transaction_amount", 0.0)
    tx_amt = transaction["amount"]

    deviation = 1.0 # default
    if avg_tx > 0:
        deviation = tx_amt / avg_tx
        if deviation > 5.0:
            score += 25
            fraud_types.append("ABNORMAL_AMOUNT")
            reasons.append(f"Transaction amount is {deviation:.1f}x larger than historical average.")
            explanations.append({"factor": "high_amount_deviation", "impact": "+25"})
        elif deviation > 2.0:
            score += 10
            # don't append fraud_type for a slight deviation, but append reason
            reasons.append(f"Transaction amount is slightly higher({deviation:.1f}x) than average.")
            explanations.append({"factor": "amount_deviation", "impact": "+10"})
    
    # 4. Beneficiary check
    recent_beneficiaries = user_history.get("recent_beneficiaries", set())
    if transaction["beneficiary_id"] not in recent_beneficiaries:
        score += 20
        fraud_types.append("NEW_BENEFICIARY")
        reasons.append(f"First-time transfer to beneficiary {transaction['beneficiary_id']}")
        explanations.append({"factor": "new_beneficiary", "impact": "+20"})

    # Output score capped at 100
    return min(score, 100), fraud_types, reasons, explanations
