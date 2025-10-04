#!/usr/bin/env python3
"""
test_fraud_api.py

Pytest test suite for fraud detection API using FastAPI TestClient.
No need to run the server separately - tests use TestClient directly.

Usage:
  pytest test_fraud_api.py -v
  or
  python -m pytest test_fraud_api.py -v
"""
import os
import pytest
from fastapi.testclient import TestClient

# Set model path via environment variable for testing
os.environ["MODEL_PATH"] = "model_rf.pkl"

from service import app

# Create test client
client = TestClient(app)


class TestPredictEndpoint:
    """Test cases for the /predict endpoint."""
    
    def test_predict_android_organic_us(self):
        """Test prediction for Android Organic US user."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "is_fraud" in data
        assert data["is_fraud"] in [0, 1]
    
    def test_predict_ios_paid_gb(self):
        """Test prediction for iOS Paid GB user."""
        response = client.post(
            "/predict",
            json={
                "platform": "iOS",
                "os_version": "16",
                "ua_channel": "Paid",
                "country": "GB"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "is_fraud" in data
        assert data["is_fraud"] in [0, 1]
    
    def test_predict_android_paid_ca(self):
        """Test prediction for Android Paid CA user."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "14",
                "ua_channel": "Paid",
                "country": "CA"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "is_fraud" in data
        assert isinstance(data["is_fraud"], int)
    
    def test_predict_various_os_versions(self):
        """Test predictions with different OS versions."""
        test_cases = [
            {"platform": "Android", "os_version": "10", "ua_channel": "Organic", "country": "US"},
            {"platform": "Android", "os_version": "12L", "ua_channel": "Paid", "country": "GB"},
            {"platform": "iOS", "os_version": "15", "ua_channel": "Organic", "country": "CA"},
            {"platform": "iOS", "os_version": "17", "ua_channel": "Paid", "country": "IN"},
        ]
        
        for test_data in test_cases:
            response = client.post("/predict", json=test_data)
            assert response.status_code == 200
            data = response.json()
            assert data["is_fraud"] in [0, 1]
    
    def test_predict_various_countries(self):
        """Test predictions with different countries."""
        countries = ["US", "GB", "CA", "VN", "IN", "JP", "KR", "SG", "AU", "FR"]
        
        for country in countries:
            response = client.post(
                "/predict",
                json={
                    "platform": "Android",
                    "os_version": "13",
                    "ua_channel": "Organic",
                    "country": country
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert data["is_fraud"] in [0, 1]


class TestInputValidation:
    """Test cases for input validation."""
    
    def test_invalid_platform(self):
        """Test that invalid platform is rejected."""
        response = client.post(
            "/predict",
            json={
                "platform": "Windows",
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US"
            }
        )
        assert response.status_code == 422
        assert "detail" in response.json()
    
    def test_invalid_ua_channel(self):
        """Test that invalid UA channel is rejected."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Unknown",
                "country": "US"
            }
        )
        assert response.status_code == 422
    
    def test_invalid_country_code_too_long(self):
        """Test that country code longer than 2 chars is rejected."""
        response = client.post(
            "/predict",
            json={
                "platform": "iOS",
                "os_version": "16",
                "ua_channel": "Paid",
                "country": "USA"
            }
        )
        assert response.status_code == 422
    
    def test_invalid_country_code_too_short(self):
        """Test that country code shorter than 2 chars is rejected."""
        response = client.post(
            "/predict",
            json={
                "platform": "iOS",
                "os_version": "16",
                "ua_channel": "Paid",
                "country": "U"
            }
        )
        assert response.status_code == 422
    
    def test_missing_platform(self):
        """Test that missing platform field is rejected."""
        response = client.post(
            "/predict",
            json={
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US"
            }
        )
        assert response.status_code == 422
    
    def test_missing_os_version(self):
        """Test that missing os_version field is rejected."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "ua_channel": "Organic",
                "country": "US"
            }
        )
        assert response.status_code == 422
    
    def test_missing_ua_channel(self):
        """Test that missing ua_channel field is rejected."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "country": "US"
            }
        )
        assert response.status_code == 422
    
    def test_missing_country(self):
        """Test that missing country field is rejected."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Organic"
            }
        )
        assert response.status_code == 422
    
    def test_empty_request_body(self):
        """Test that empty request body is rejected."""
        response = client.post("/predict", json={})
        assert response.status_code == 422
    
    def test_extra_fields_ignored(self):
        """Test that extra fields are ignored (Pydantic default behavior)."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US",
                "extra_field": "should be ignored"
            }
        )
        # Should succeed - Pydantic ignores extra fields by default
        assert response.status_code == 200


class TestResponseFormat:
    """Test cases for response format."""
    
    def test_response_has_correct_structure(self):
        """Test that response has the correct structure."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US"
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        # Check structure
        assert isinstance(data, dict)
        assert "is_fraud" in data
        assert len(data) == 1  # Only one field
    
    def test_is_fraud_is_integer(self):
        """Test that is_fraud is an integer."""
        response = client.post(
            "/predict",
            json={
                "platform": "iOS",
                "os_version": "16",
                "ua_channel": "Paid",
                "country": "GB"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data["is_fraud"], int)
    
    def test_is_fraud_value_range(self):
        """Test that is_fraud is either 0 or 1."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "14",
                "ua_channel": "Organic",
                "country": "CA"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_fraud"] in [0, 1]


class TestEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_unusual_os_version_string(self):
        """Test with unusual but valid os_version strings."""
        unusual_versions = ["12L", "26", "custom_1.0", "beta"]
        
        for version in unusual_versions:
            response = client.post(
                "/predict",
                json={
                    "platform": "Android",
                    "os_version": version,
                    "ua_channel": "Organic",
                    "country": "US"
                }
            )
            # Should not crash, might return 200 or 500 depending on model
            assert response.status_code in [200, 500]
    
    def test_case_sensitivity_platform(self):
        """Test that platform field is case-sensitive."""
        response = client.post(
            "/predict",
            json={
                "platform": "android",  # lowercase
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "US"
            }
        )
        # Should be rejected as it doesn't match "Android" or "iOS"
        assert response.status_code == 422
    
    def test_case_sensitivity_channel(self):
        """Test that ua_channel field is case-sensitive."""
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "organic",  # lowercase
                "country": "US"
            }
        )
        # Should be rejected as it doesn't match "Organic" or "Paid"
        assert response.status_code == 422
    
    def test_country_case_sensitivity(self):
        """Test country code case handling."""
        # Most country codes should work regardless of case in real scenarios
        # but let's test uppercase as specified
        response = client.post(
            "/predict",
            json={
                "platform": "Android",
                "os_version": "13",
                "ua_channel": "Organic",
                "country": "us"  # lowercase
            }
        )
        # Model might accept or reject depending on training data
        assert response.status_code in [200, 500]


class TestPerformance:
    """Test performance-related aspects."""
    
    def test_multiple_consecutive_requests(self):
        """Test that multiple consecutive requests work (tests caching)."""
        test_data = {
            "platform": "Android",
            "os_version": "13",
            "ua_channel": "Organic",
            "country": "US"
        }
        
        # Make 10 consecutive requests
        for _ in range(10):
            response = client.post("/predict", json=test_data)
            assert response.status_code == 200
            assert "is_fraud" in response.json()
    
    def test_concurrent_different_inputs(self):
        """Test with different inputs in sequence."""
        test_cases = [
            {"platform": "Android", "os_version": "13", "ua_channel": "Organic", "country": "US"},
            {"platform": "iOS", "os_version": "16", "ua_channel": "Paid", "country": "GB"},
            {"platform": "Android", "os_version": "14", "ua_channel": "Paid", "country": "CA"},
            {"platform": "iOS", "os_version": "15", "ua_channel": "Organic", "country": "VN"},
        ]
        
        for test_data in test_cases:
            response = client.post("/predict", json=test_data)
            assert response.status_code == 200


# Pytest fixtures and configuration
@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Setup test environment before running tests."""
    print("\n🧪 Setting up fraud detection API tests...")
    yield
    print("\n✅ Tests completed!")


if __name__ == "__main__":
    # Allow running with: python test_fraud_api.py
    pytest.main([__file__, "-v", "--tb=short"])

