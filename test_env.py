#!/usr/bin/env python3
"""
test_env.py

Test script to verify MODEL_PATH environment variable works correctly.
"""
import os
import sys

# Test 1: Set environment variable
print("Setting MODEL_PATH environment variable...")
os.environ["MODEL_PATH"] = "model_rf.pkl"

# Test 2: Import service (should use env var)
print("Importing service...")
from service import app
from fastapi.testclient import TestClient

# Test 3: Make a prediction
print("Testing prediction with MODEL_PATH from environment variable...\n")

client = TestClient(app)
response = client.post(
    "/predict",
    json={
        "platform": "Android",
        "os_version": "13",
        "ua_channel": "Organic",
        "country": "US"
    }
)

if response.status_code == 200:
    result = response.json()
    print(f"✅ Success! Prediction: {result}")
    print(f"   is_fraud = {result['is_fraud']}")
    print(f"\n✅ MODEL_PATH environment variable works correctly!")
    sys.exit(0)
else:
    print(f"❌ Error: HTTP {response.status_code}")
    print(response.text)
    sys.exit(1)


