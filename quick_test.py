#!/usr/bin/env python3
"""
quick_test.py

Quick test to verify the fraud detection API is working.

Usage:
  python quick_test.py
"""
import requests
import sys

BASE_URL = "http://localhost:8000"

def test_api():
    """Quick API test."""
    print("Testing Fraud Detection API...\n")
    
    # Test case
    test_data = {
        "platform": "Android",
        "os_version": "13",
        "ua_channel": "Organic",
        "country": "US"
    }
    
    try:
        print(f"Input: {test_data}")
        response = requests.post(f"{BASE_URL}/predict", json=test_data, timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            fraud_status = "FRAUD" if result['is_fraud'] == 1 else "LEGITIMATE"
            print(f"Output: {result}")
            print(f"Status: {fraud_status}")
            print("\n✅ API is working correctly!")
            return True
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to API")
        print("\nStart the service first:")
        print("  python service.py --model model_rf.pkl --port 8000")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_api()
    sys.exit(0 if success else 1)


