#!/bin/bash
# Linux/Mac shell script to run the fraud detection service
# Sets MODEL_PATH environment variable and starts the service

export MODEL_PATH=model_rf.pkl
echo "Using model: $MODEL_PATH"
python service.py --port 8000


