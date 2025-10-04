#!/usr/bin/env python3
"""
test_service.py

Test script for the fraud detection service.
Can be used to test the API endpoints.

Usage:
  # First, start the service in another terminal:
  python service.py --model model_rf.pkl
  
  # Then run this test script:
  python test_service.py
"""
import requests
import json


BASE_URL = "http://localhost:8000"


def test_prediction():
    """Test the prediction endpoint with sample data."""
    print("Testing prediction endpoint...")
    
    # Sample test cases
    test_cases = [
        {
            "name": "Android user - Organic",
            "data": {
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US"
            }
        },
        {
            "name": "iOS user - Paid",
            "data": {
                "platform": "iOS",
                "os_version": "16",
                "ua_channel": "Paid",
                "country": "GB"
            }
        },
        {
            "name": "Android user - Organic - Canada",
            "data": {
                "platform": "Android",
                "os_version": "14",
                "ua_channel": "Organic",
                "country": "CA"
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\nTest: {test_case['name']}")
        print(f"Input: {json.dumps(test_case['data'], indent=2)}")
        
        response = requests.post(f"{BASE_URL}/predict", json=test_case["data"])
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Prediction: is_fraud = {result['is_fraud']} ({'FRAUD' if result['is_fraud'] == 1 else 'LEGITIMATE'})")
        else:
            print(f"Error: {response.text}")
        print("-" * 60)


def test_invalid_input():
    """Test with invalid input to check validation."""
    print("\nTesting input validation with invalid data...")
    
    invalid_data = {
        "platform": "Windows",  # Invalid platform
        "os_version": "13",
        "ua_channel": "Organic",
        "country": "USA"  # Should be 2 characters
    }
    
    print(f"Input: {json.dumps(invalid_data, indent=2)}")
    response = requests.post(f"{BASE_URL}/predict", json=invalid_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}\n")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Fraud Detection Service - Test Suite")
    print("=" * 60 + "\n")
    
    try:
        # Test predictions
        test_prediction()
        
        # Test validation
        test_invalid_input()
        
        print("\nAll tests completed!")
        
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the service.")
        print("Make sure the service is running with:")
        print("  python service.py --model model_rf.pkl")


if __name__ == "__main__":
    main()

