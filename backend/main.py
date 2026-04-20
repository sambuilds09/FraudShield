import os
import time
from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers import transactions, auth
from .ml.model import load_model

# Create DB Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FraudShield AI",
    description="Real-time B2B fraud detection SaaS",
    version="1.0.0"
)

# CORS Middleware for React frontend
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:8000,http://localhost").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS, 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Timing middleware for performance verification
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time-Ms"] = str(round(process_time * 1000, 2))
    return response

@app.on_event("startup")
def on_startup():
    print("Starting FraudShield AI backend...")
    print("Loading ML model into memory for low-latency inference...")
    # load_model() internally prints a warning if model files aren't found.
    load_model()

# Include Routers
app.include_router(auth.router)
app.include_router(transactions.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to FraudShield AI API. Go to /docs for the API reference."}
