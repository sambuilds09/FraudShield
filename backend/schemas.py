from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime

class ExplanationFactor(BaseModel):
    factor: str
    impact: str

class TransactionRequest(BaseModel):
    transaction_id: str
    user_id: int
    amount: float
    timestamp: datetime
    device_id: str
    location: str
    beneficiary_id: str

class TransactionResponse(BaseModel):
    transaction_id: str
    risk_score: float
    risk_level: str
    fraud_type: List[str]
    reasons: List[str]
    explanations: List[ExplanationFactor]
    recommended_action: str

class UserCreate(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
