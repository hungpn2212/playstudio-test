# Testing Guide

## Overview

This project uses **pytest** with FastAPI's `TestClient` for testing. The key advantage is that **you don't need to run the server separately** - the tests use FastAPI's built-in test client.

## Test File Structure

### `test_fraud_api.py`
Comprehensive pytest test suite with 24 tests organized into 5 test classes:

1. **TestPredictEndpoint** (5 tests)
   - Tests valid prediction scenarios
   - Tests with different platforms, OS versions, countries
   
2. **TestInputValidation** (10 tests)
   - Tests invalid inputs are rejected
   - Tests missing required fields
   - Tests field validation rules
   
3. **TestResponseFormat** (3 tests)
   - Tests response structure
   - Tests data types
   - Tests value ranges
   
4. **TestEdgeCases** (4 tests)
   - Tests unusual but valid inputs
   - Tests case sensitivity
   - Tests edge cases
   
5. **TestPerformance** (2 tests)
   - Tests multiple consecutive requests
   - Tests model caching works correctly

## Running Tests

### Run All Tests
```bash
pytest test_fraud_api.py -v
```

**Output:**
```
24 passed in 3.44s
```

### Run Specific Test Class
```bash
# Only input validation tests
pytest test_fraud_api.py::TestInputValidation -v

# Only prediction tests
pytest test_fraud_api.py::TestPredictEndpoint -v

# Only response format tests
pytest test_fraud_api.py::TestResponseFormat -v
```

### Run Specific Test
```bash
pytest test_fraud_api.py::TestPredictEndpoint::test_predict_android_organic_us -v
```

### Run with Different Output Formats

**Quiet mode (less verbose):**
```bash
pytest test_fraud_api.py -q
```

**Show test durations:**
```bash
pytest test_fraud_api.py -v --durations=10
```

**Show detailed output for failed tests:**
```bash
pytest test_fraud_api.py -v --tb=long
```

**Run with coverage:**
```bash
pip install pytest-cov
pytest test_fraud_api.py --cov=service --cov-report=term-missing
```

## Test Coverage

The tests cover:

✅ Valid prediction scenarios  
✅ Invalid input rejection  
✅ Missing field validation  
✅ Response format validation  
✅ Edge cases (unusual inputs, case sensitivity)  
✅ Performance (caching, consecutive requests)  
✅ Different platforms (Android, iOS)  
✅ Different OS versions  
✅ Different countries  
✅ Different UA channels (Organic, Paid)  

## How It Works

### FastAPI TestClient

The tests use FastAPI's `TestClient` which:
- Creates an in-memory test instance of the API
- Doesn't require the server to be running
- Executes requests synchronously (no async needed)
- Returns responses immediately

```python
from fastapi.testclient import TestClient
from service import app

client = TestClient(app)

# Make a request
response = client.post("/predict", json={...})

# Check response
assert response.status_code == 200
assert response.json()["is_fraud"] in [0, 1]
```

### Test Organization

Tests are organized into classes for better structure:

```python
class TestPredictEndpoint:
    """Test cases for the /predict endpoint."""
    
    def test_predict_android_organic_us(self):
        """Test prediction for Android Organic US user."""
        response = client.post("/predict", json={...})
        assert response.status_code == 200
```

### Fixtures

The test file includes a session-level fixture:

```python
@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Setup test environment before running tests."""
    print("\n🧪 Setting up fraud detection API tests...")
    yield
    print("\n✅ Tests completed!")
```

## Continuous Integration

You can add these tests to CI/CD pipelines:

### GitHub Actions Example
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - run: pip install -r requirements.txt
      - run: pytest test_fraud_api.py -v
```

## Legacy Test Scripts

For manual testing with a running server:

### Quick Test
```bash
# Terminal 1: Start server
python service.py --model model_rf.pkl --port 8000

# Terminal 2: Run test
python quick_test.py
```

### Comprehensive Manual Tests
```bash
# Terminal 1: Start server
python service.py --model model_rf.pkl --port 8000

# Terminal 2: Run tests
python test_service.py
python test_api.py
```

## Best Practices

1. **Always run tests before committing**
   ```bash
   pytest test_fraud_api.py -v
   ```

2. **Add new tests for new features**
   - Add to appropriate test class
   - Follow naming convention: `test_<description>`
   - Include docstring explaining what is tested

3. **Use descriptive test names**
   - Good: `test_invalid_platform_rejected`
   - Bad: `test_1`

4. **Keep tests independent**
   - Each test should work standalone
   - Don't rely on test execution order
   - Use fixtures for setup/teardown

5. **Test both positive and negative cases**
   - Test valid inputs work
   - Test invalid inputs are rejected

## Troubleshooting

### Model not found error
```
FileNotFoundError: Model file not found: model_rf.pkl
```
**Solution:** Train the model first:
```bash
python train.py --data fake_users.csv --out model_rf.pkl
```

### Import errors
```
ModuleNotFoundError: No module named 'pytest'
```
**Solution:** Install dependencies:
```bash
pip install -r requirements.txt
```

### Tests timing out
If tests are slow, check:
- Model file size
- First model load takes longer (caching helps subsequent tests)
- Use `pytest -v --durations=10` to see slow tests

## Summary

**Advantages of this testing approach:**

✅ **No server needed** - tests use TestClient  
✅ **Fast execution** - runs in ~3 seconds  
✅ **Comprehensive coverage** - 24 tests covering all scenarios  
✅ **Easy to run** - simple `pytest` command  
✅ **CI/CD ready** - works in automated pipelines  
✅ **Well organized** - tests grouped by functionality  
✅ **Good documentation** - each test has a clear docstring  

**Commands to remember:**
```bash
# Run all tests
pytest test_fraud_api.py -v

# Run specific class
pytest test_fraud_api.py::TestInputValidation -v

# Run with coverage
pytest test_fraud_api.py --cov=service -v
```


