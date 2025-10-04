#!/usr/bin/env python3
"""
service.py

Fraud detection service that loads a trained model and serves predictions.

Usage:
  python service.py --model model_rf.pkl --host 0.0.0.0 --port 8000
  
  Or set MODEL_PATH environment variable:
  export MODEL_PATH=model_rf.pkl  # Linux/Mac
  set MODEL_PATH=model_rf.pkl     # Windows CMD
  $env:MODEL_PATH="model_rf.pkl"  # Windows PowerShell
  python service.py
"""
import argparse
import os
import joblib
import pandas as pd
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from models import FraudDetectionInput, FraudDetectionOutput

# Global model variable - loaded once at startup
_model = None
_model_path = None


def load_model(model_path: str):
    """
    Load the trained model from disk.
    
    Args:
        model_path: Path to the trained model file (.pkl)
        
    Returns:
        Loaded sklearn pipeline model
    """
    global _model, _model_path
    
    # Return cached model if already loaded for this path
    if _model is not None and _model_path == model_path:
        return _model
    
    if not Path(model_path).exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    try:
        _model = joblib.load(model_path)
        _model_path = model_path
        print(f"Model loaded from {model_path}")
        return _model
    except Exception as e:
        raise RuntimeError(f"Failed to load model: {e}")


def predict(input_data: FraudDetectionInput, model_path: str) -> FraudDetectionOutput:
    """
    Make a fraud prediction for the given input.
    
    Args:
        input_data: Input features for prediction
        model_path: Path to the model file
        
    Returns:
        FraudDetectionOutput with prediction result
    """
    # Load model
    model = load_model(model_path)
    
    # Convert Pydantic model to dict, then to DataFrame
    # DataFrame is required by sklearn's ColumnTransformer pipeline
    df = pd.DataFrame([input_data.model_dump()])
    
    # Get prediction
    try:
        prediction = model.predict(df)[0]
        return FraudDetectionOutput(is_fraud=int(prediction))
    except Exception as e:
        raise RuntimeError(f"Prediction failed: {e}")


# Initialize FastAPI app
app = FastAPI(
    title="Fraud Detection API",
    description="API for detecting fraudulent user behavior using machine learning",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/predict", response_model=FraudDetectionOutput)
async def predict_endpoint(input_data: FraudDetectionInput):
    """
    Predict fraud for a given user session.
    
    Args:
        input_data: User session data (platform, os_version, ua_channel, country)
        
    Returns:
        Fraud prediction: is_fraud (0 = legitimate, 1 = fraud)
    """
    # Get model path from app state or environment variable
    model_path = getattr(app.state, "model_path", None) or os.getenv("MODEL_PATH", "model_rf.pkl")
    
    try:
        result = predict(input_data, model_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


def main(model_path: str, host: str, port: int, reload: bool) -> None:
    """
    Run the fraud detection service.
    
    Args:
        model_path: Path to the trained model
        host: Host to bind to
        port: Port to bind to
        reload: Enable auto-reload for development
    """
    # Store model path in app state
    app.state.model_path = model_path
    
    # Run the service
    uvicorn.run(
        "service:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fraud Detection Service")
    parser.add_argument(
        "--model",
        default=None,
        help="Path to trained model file (overrides MODEL_PATH env var)"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind to"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind to"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload (development mode)"
    )
    args = parser.parse_args()
    
    # Determine model path: CLI arg > env var > default
    model_path = args.model or os.getenv("MODEL_PATH", "model_rf.pkl")
    
    print(f"Using model: {model_path}")
    
    main(
        model_path=model_path,
        host=args.host,
        port=args.port,
        reload=args.reload
    )

