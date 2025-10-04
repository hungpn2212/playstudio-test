# Fraud Detection API

A machine learning-based fraud detection service using Random Forest classifier with FastAPI.

## Features

- **Simple API**: Single `/predict` endpoint
- **Fast**: Model caching with `@lru_cache` for instant predictions after first load
- **Validated Input**: Pydantic models ensure data integrity
- **Categorical Features Only**: Platform, OS version, UA channel, and country

## Project Structure

```
playstudio/
├── gen_data.py          # Generate synthetic fraud data
├── train.py             # Train RandomForest model
├── models.py            # Pydantic models for API
├── service.py           # FastAPI service
├── test_fraud_api.py    # Pytest test suite (main tests)
├── test_service.py      # Basic API tests (legacy)
├── test_api.py          # Comprehensive test suite (legacy)
├── quick_test.py        # Quick smoke test
├── pytest.ini           # Pytest configuration
├── .env.example         # Example environment variables
├── requirements.txt     # Python dependencies
├── fake_users.csv       # Generated dataset (8000 rows)
└── model_rf.pkl         # Trained model
```

## Setup

### Quick Setup with Makefile (Recommended)

```bash
# Check environment
make check-env

# Quick setup (install + data + train)
make quick-setup

# Verify installation
make verify

# Run tests
make test
```

See [MAKEFILE.md](MAKEFILE.md) for all available commands.

### Manual Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Verify installation:**
```bash
python -c "import fastapi, sklearn, pandas; print('✓ All dependencies installed')"
```

3. **Generate data:**
```bash
python gen_data.py --out fake_users.csv --n 8000 --seed 123
```

4. **Train model:**
```bash
python train.py --data fake_users.csv --out model_rf.pkl --n-estimators 400 --seed 7
```

## Running the Service

### Option 1: Using Command Line Arguments
```bash
python service.py --model model_rf.pkl --port 8000
```

### Option 2: Using Environment Variable
```bash
# Linux/Mac
export MODEL_PATH=model_rf.pkl
python service.py

# Windows CMD
set MODEL_PATH=model_rf.pkl
python service.py

# Windows PowerShell
$env:MODEL_PATH="model_rf.pkl"
python service.py
```

### Option 3: Using .env file (with python-dotenv)
Create a `.env` file:
```env
MODEL_PATH=model_rf.pkl
```

**Priority:** CLI argument > Environment variable > Default (`model_rf.pkl`)

The service will be available at `http://localhost:8000`

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Usage

### Endpoint: POST /predict

**Request:**
```json
{
  "platform": "Android",
  "os_version": "13",
  "ua_channel": "Organic",
  "country": "US"
}
```

**Response:**
```json
{
  "is_fraud": 0
}
```

Where `is_fraud`:
- `0` = Legitimate user
- `1` = Fraudulent user

### Input Fields

| Field | Type | Values |
|-------|------|--------|
| `platform` | string | `"Android"` or `"iOS"` |
| `os_version` | string | Any version string (e.g., `"13"`, `"16"`) |
| `ua_channel` | string | `"Organic"` or `"Paid"` |
| `country` | string | 2-letter ISO country code (e.g., `"US"`, `"GB"`) |

### Example with curl

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "platform": "iOS",
    "os_version": "16",
    "ua_channel": "Paid",
    "country": "GB"
  }'
```

### Example with Python

```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={
        "platform": "Android",
        "os_version": "13",
        "ua_channel": "Organic",
        "country": "US"
    }
)

result = response.json()
print(f"Is fraud: {result['is_fraud']}")
```

## Testing

The project uses **pytest** with FastAPI's `TestClient` - no need to run the server separately!

### Run All Tests
```bash
pytest test_fraud_api.py -v
```

### Run Specific Test Classes
```bash
# Test only prediction functionality
pytest test_fraud_api.py::TestPredictEndpoint -v

# Test only input validation
pytest test_fraud_api.py::TestInputValidation -v

# Test only response format
pytest test_fraud_api.py::TestResponseFormat -v
```

### Run with Coverage (optional)
```bash
pip install pytest-cov
pytest test_fraud_api.py --cov=service --cov-report=html
```

### Legacy Test Scripts (require running server)
```bash
# Quick test (requires server running)
python quick_test.py

# Basic tests (requires server running)
python test_service.py
```

## Performance

- **First Request**: ~100-500ms (loads model from disk)
- **Subsequent Requests**: <10ms (model cached in memory)
- **Model Caching**: Uses Python's `@lru_cache` for automatic caching

## Model Details

- **Algorithm**: Random Forest Classifier
- **Features**: 4 categorical features (platform, os_version, ua_channel, country)
- **Preprocessing**: OneHotEncoder for categorical features
- **Training**: 80/20 train/test split with stratification
- **Dataset**: 8000 samples (balanced classes)

## Notes

⚠️ **Important**: This is a demo project with randomly generated labels. In production, you would need:
1. Real labeled data with actual fraud patterns
2. Feature engineering (behavioral metrics, device fingerprinting, etc.)
3. Model monitoring and retraining pipeline
4. Authentication and rate limiting on the API
5. Proper error handling and logging

## License

MIT

