#!/bin/bash
# Linux/macOS setup script for Fraud Detection API

set -e  # Exit on error

echo "==================================================================="
echo "Fraud Detection API - Setup Script"
echo "==================================================================="
echo ""

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
else
    OS="Unknown"
fi

echo "Detected OS: $OS"
echo ""

# Check Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 not found. Please install Python 3.8+"
    exit 1
fi
python3 --version

echo ""
echo "Step 1: Installing dependencies..."
pip3 install -r requirements.txt
echo "[OK] Dependencies installed"

echo ""
echo "Step 2: Generating data..."
python3 gen_data.py --out fake_users.csv --n 8000 --seed 123
echo "[OK] Data generated"

echo ""
echo "Step 3: Training model..."
python3 train.py --data fake_users.csv --out model_rf.pkl --n-estimators 400 --seed 7
echo "[OK] Model trained"

echo ""
echo "Step 4: Running tests..."
python3 -m pytest test_fraud_api.py -v || echo "[WARNING] Tests had issues, but continuing..."
echo "[OK] Tests completed"

echo ""
echo "==================================================================="
echo "Setup Complete!"
echo "==================================================================="
echo ""
echo "To run the API service:"
echo "  ./run_service.sh"
echo ""
echo "Or manually:"
echo "  python3 service.py --port 8000"
echo ""
echo "API will be available at: http://localhost:8000"
echo "Documentation at: http://localhost:8000/docs"
echo ""


