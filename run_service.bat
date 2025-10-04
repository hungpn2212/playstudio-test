@echo off
REM Windows batch script to run the fraud detection service
REM Sets MODEL_PATH environment variable and starts the service

set MODEL_PATH=model_rf.pkl
echo Using model: %MODEL_PATH%
python service.py --port 8000


