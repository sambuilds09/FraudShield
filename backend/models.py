from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True, nullable=False) # External ID or generated
    user_id = Column(Integer, index=True, nullable=False)
    beneficiary_id = Column(String, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    device_id = Column(String, nullable=False)
    location = Column(String, nullable=False)
    
    risk_logs = relationship("RiskLog", back_populates="transaction")

class RiskLog(Base):
    __tablename__ = "risk_logs"

    id = Column(Integer, primary_key=True, index=True)
    transaction_internal_id = Column(Integer, ForeignKey("transactions.id"))
    transaction_id = Column(String, index=True) # Redundant but good for quick lookup
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False) # LOW, MEDIUM, HIGH
    fraud_type = Column(JSON, default=list) # List of matched patterns
    reasons = Column(JSON, default=list)
    explanations = Column(JSON, default=list) # Dicts with factor, impact
    recommended_action = Column(String, nullable=False) # ALLOW, WARN, BLOCK
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    transaction = relationship("Transaction", back_populates="risk_logs")
