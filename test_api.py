#!/usr/bin/env python3
"""
test_api.py

Comprehensive test suite for the fraud detection API.

Usage:
  # Start the service first:
  python service.py --model model_rf.pkl --port 8000
  
  # Then run tests:
  python test_api.py
"""
import requests
import json
import time
from typing import Dict, Any


BASE_URL = "http://localhost:8000"


def test_predict_valid_inputs():
    """Test prediction with various valid input combinations."""
    print("=" * 70)
    print("TEST 1: Valid Inputs")
    print("=" * 70)
    
    test_cases = [
        {
            "name": "Android - Organic - US",
            "data": {
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US"
            }
        },
        {
            "name": "iOS - Paid - UK",
            "data": {
                "platform": "iOS",
                "os_version": "16",
                "ua_channel": "Paid",
                "country": "GB"
            }
        },
        {
            "name": "Android - Paid - Canada",
            "data": {
                "platform": "Android",
                "os_version": "14",
                "ua_channel": "Paid",
                "country": "CA"
            }
        },
        {
            "name": "iOS - Organic - Vietnam",
            "data": {
                "platform": "iOS",
                "os_version": "17",
                "ua_channel": "Organic",
                "country": "VN"
            }
        },
        {
            "name": "Android - Organic - India",
            "data": {
                "platform": "Android",
                "os_version": "12",
                "ua_channel": "Organic",
                "country": "IN"
            }
        }
    ]
    
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        try:
            response = requests.post(f"{BASE_URL}/predict", json=test_case["data"], timeout=5)
            
            if response.status_code == 200:
                result = response.json()
                fraud_status = "FRAUD" if result['is_fraud'] == 1 else "LEGITIMATE"
                print(f"✓ Test {i}/{len(test_cases)}: {test_case['name']} -> {fraud_status}")
                passed += 1
            else:
                print(f"✗ Test {i}/{len(test_cases)}: {test_case['name']} -> HTTP {response.status_code}")
                failed += 1
        except Exception as e:
            print(f"✗ Test {i}/{len(test_cases)}: {test_case['name']} -> Error: {e}")
            failed += 1
    
    print(f"\nResults: {passed} passed, {failed} failed\n")
    return failed == 0


def test_predict_invalid_platform():
    """Test prediction with invalid platform."""
    print("=" * 70)
    print("TEST 2: Invalid Platform")
    print("=" * 70)
    
    invalid_data = {
        "platform": "Windows",
        "os_version": "13",
        "ua_channel": "Organic",
        "country": "US"
    }
    
    response = requests.post(f"{BASE_URL}/predict", json=invalid_data, timeout=5)
    
    if response.status_code == 422:
        print("✓ Correctly rejected invalid platform (Windows)")
        print(f"  Status: {response.status_code} - Validation Error\n")
        return True
    else:
        print(f"✗ Expected 422, got {response.status_code}\n")
        return False


def test_predict_invalid_channel():
    """Test prediction with invalid UA channel."""
    print("=" * 70)
    print("TEST 3: Invalid UA Channel")
    print("=" * 70)
    
    invalid_data = {
        "platform": "Android",
        "os_version": "13",
        "ua_channel": "Unknown",
        "country": "US"
    }
    
    response = requests.post(f"{BASE_URL}/predict", json=invalid_data, timeout=5)
    
    if response.status_code == 422:
        print("✓ Correctly rejected invalid UA channel (Unknown)")
        print(f"  Status: {response.status_code} - Validation Error\n")
        return True
    else:
        print(f"✗ Expected 422, got {response.status_code}\n")
        return False


def test_predict_invalid_country():
    """Test prediction with invalid country code."""
    print("=" * 70)
    print("TEST 4: Invalid Country Code")
    print("=" * 70)
    
    invalid_data = {
        "platform": "iOS",
        "os_version": "16",
        "ua_channel": "Paid",
        "country": "USA"  # Should be 2 characters
    }
    
    response = requests.post(f"{BASE_URL}/predict", json=invalid_data, timeout=5)
    
    if response.status_code == 422:
        print("✓ Correctly rejected invalid country code (USA)")
        print(f"  Status: {response.status_code} - Validation Error\n")
        return True
    else:
        print(f"✗ Expected 422, got {response.status_code}\n")
        return False


def test_predict_missing_fields():
    """Test prediction with missing required fields."""
    print("=" * 70)
    print("TEST 5: Missing Required Fields")
    print("=" * 70)
    
    invalid_data = {
        "platform": "Android",
        "os_version": "13"
        # Missing ua_channel and country
    }
    
    response = requests.post(f"{BASE_URL}/predict", json=invalid_data, timeout=5)
    
    if response.status_code == 422:
        print("✓ Correctly rejected missing required fields")
        print(f"  Status: {response.status_code} - Validation Error\n")
        return True
    else:
        print(f"✗ Expected 422, got {response.status_code}\n")
        return False


def test_response_time():
    """Test API response time (should be fast with caching)."""
    print("=" * 70)
    print("TEST 6: Response Time Test")
    print("=" * 70)
    
    test_data = {
        "platform": "Android",
        "os_version": "13",
        "ua_channel": "Organic",
        "country": "US"
    }
    
    times = []
    num_requests = 10
    
    for i in range(num_requests):
        start = time.time()
        response = requests.post(f"{BASE_URL}/predict", json=test_data, timeout=5)
        elapsed = (time.time() - start) * 1000  # Convert to ms
        times.append(elapsed)
        
        if response.status_code != 200:
            print(f"✗ Request {i+1} failed with status {response.status_code}\n")
            return False
    
    avg_time = sum(times) / len(times)
    min_time = min(times)
    max_time = max(times)
    
    print(f"  Requests: {num_requests}")
    print(f"  Average response time: {avg_time:.2f}ms")
    print(f"  Min: {min_time:.2f}ms, Max: {max_time:.2f}ms")
    
    if avg_time < 100:  # Should be very fast with caching
        print(f"✓ Response time is excellent (<100ms)\n")
        return True
    elif avg_time < 500:
        print(f"✓ Response time is good (<500ms)\n")
        return True
    else:
        print(f"⚠ Response time is slow (>{avg_time:.2f}ms)\n")
        return False


def test_multiple_os_versions():
    """Test with different OS versions."""
    print("=" * 70)
    print("TEST 7: Different OS Versions")
    print("=" * 70)
    
    android_versions = ["10", "11", "12", "12L", "13", "14", "15", "16"]
    ios_versions = ["13", "14", "15", "16", "17", "18"]
    
    passed = 0
    failed = 0
    
    # Test Android versions
    for version in android_versions[:3]:  # Test first 3
        data = {
            "platform": "Android",
            "os_version": version,
            "ua_channel": "Organic",
            "country": "US"
        }
        response = requests.post(f"{BASE_URL}/predict", json=data, timeout=5)
        if response.status_code == 200:
            passed += 1
        else:
            failed += 1
    
    # Test iOS versions
    for version in ios_versions[:3]:  # Test first 3
        data = {
            "platform": "iOS",
            "os_version": version,
            "ua_channel": "Paid",
            "country": "GB"
        }
        response = requests.post(f"{BASE_URL}/predict", json=data, timeout=5)
        if response.status_code == 200:
            passed += 1
        else:
            failed += 1
    
    print(f"✓ Tested {passed} different OS versions successfully")
    print(f"  Results: {passed} passed, {failed} failed\n")
    return failed == 0


def check_service_running():
    """Check if the service is running."""
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=2)
        return response.status_code == 200
    except:
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("FRAUD DETECTION API - COMPREHENSIVE TEST SUITE")
    print("=" * 70 + "\n")
    
    # Check if service is running
    if not check_service_running():
        print("❌ ERROR: Service is not running!")
        print("\nPlease start the service first:")
        print("  python service.py --model model_rf.pkl --port 8000\n")
        return
    
    print("✓ Service is running\n")
    
    # Run all tests
    results = []
    
    results.append(("Valid Inputs", test_predict_valid_inputs()))
    results.append(("Invalid Platform", test_predict_invalid_platform()))
    results.append(("Invalid Channel", test_predict_invalid_channel()))
    results.append(("Invalid Country", test_predict_invalid_country()))
    results.append(("Missing Fields", test_predict_missing_fields()))
    results.append(("Response Time", test_response_time()))
    results.append(("Multiple OS Versions", test_multiple_os_versions()))
    
    # Summary
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    failed = sum(1 for _, result in results if not result)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")
    
    print(f"\nTotal: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("\n🎉 All tests passed! API is working perfectly!\n")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please review.\n")


if __name__ == "__main__":
    main()

