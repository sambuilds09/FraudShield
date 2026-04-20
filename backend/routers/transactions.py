from fastapi import APIRouter, Depends, BackgroundTasks, Request
from sqlalchemy.orm import Session
from .. import schemas, models
from ..database import get_db, redis_client
from ..services.fraud_detection import perform_fraud_check
from ..auth.jwt_handler import get_current_user
import json

router = APIRouter(
    prefix="/transactions",
    tags=["transactions"]
)

# Optional rate limiter logic using redis
def check_rate_limit(request: Request):
    client_ip = request.client.host
    key = f"rate_limit:{client_ip}"
    current = redis_client.get(key)
    if current and int(current) > 100:
        # Just simple simulation for rate limit
        pass
    else:
        redis_client.incr(key)
        redis_client.expire(key, 60) # 60 seconds

async def async_log_transaction(db: Session, request_data: dict, response_data: dict):
    # Log to Postgre
    db_transaction = models.Transaction(
        transaction_id=request_data["transaction_id"],
        user_id=request_data["user_id"],
        beneficiary_id=request_data["beneficiary_id"],
        amount=request_data["amount"],
        timestamp=request_data["timestamp"],
        device_id=request_data["device_id"],
        location=request_data["location"]
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)

    db_risk_log = models.RiskLog(
        transaction_internal_id=db_transaction.id,
        transaction_id=db_transaction.transaction_id,
        risk_score=response_data["risk_score"],
        risk_level=response_data["risk_level"],
        fraud_type=response_data["fraud_type"],
        reasons=response_data["reasons"],
        explanations=[ex.dict() for ex in response_data["explanations"]],
        recommended_action=response_data["recommended_action"]
    )
    db.add(db_risk_log)
    db.commit()
    
    # Update Redis Features
    user_id = request_data["user_id"]
    redis_key = f"user:{user_id}:features"
    current_data_str = redis_client.get(redis_key)
    if current_data_str:
        current_data = json.loads(current_data_str)
        devices = set(current_data.get("devices", []))
        devices.add(request_data["device_id"])
        
        locations = set(current_data.get("locations", []))
        locations.add(request_data["location"])

        beneficiaries = set(current_data.get("beneficiaries", []))
        beneficiaries.add(request_data["beneficiary_id"])

        current_data["devices"] = list(devices)
        current_data["locations"] = list(locations)
        current_data["beneficiaries"] = list(beneficiaries)
        
        # update average amount (simplified EMA)
        prev_avg = current_data.get("avg_amount", 0.0)
        current_data["avg_amount"] = (prev_avg * 0.9) + (request_data["amount"] * 0.1)
        
        current_data["velocity_1h"] = current_data.get("velocity_1h", 0) + 1
    else:
        current_data = {
            "devices": [request_data["device_id"]],
            "locations": [request_data["location"]],
            "beneficiaries": [request_data["beneficiary_id"]],
            "avg_amount": request_data["amount"],
            "velocity_1h": 1
        }
    
    redis_client.set(redis_key, json.dumps(current_data), ex=3600*24) # expire in 24h

@router.post("/check", response_model=schemas.TransactionResponse)
async def check_transaction(
    request: Request,
    transaction: schemas.TransactionRequest, 
    background_tasks: BackgroundTasks, 
    db: Session = Depends(get_db)):
    
    check_rate_limit(request)
    
    transaction_dict = transaction.dict()

    # 1. Fetch from ML + Rules Engine
    response_data = perform_fraud_check(transaction_dict, redis_client)

    # 2. Async Logging to prevent blocking
    background_tasks.add_task(async_log_transaction, db, transaction_dict, response_data)

    return response_data
