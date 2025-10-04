# Environment Configuration Guide

## Overview

The fraud detection service supports configuring the model path through environment variables, making it easier to deploy in different environments (development, staging, production).

## Configuration Priority

The service uses the following priority order for the model path:

1. **CLI Argument** (`--model`) - Highest priority
2. **Environment Variable** (`MODEL_PATH`)
3. **Default Value** (`model_rf.pkl`) - Lowest priority

## Usage Examples

### 1. Using CLI Argument (Override Everything)

```bash
python service.py --model /path/to/custom_model.pkl
```

**Use case:** Testing with different models

### 2. Using Environment Variable

#### Linux/Mac (Bash/Zsh)
```bash
export MODEL_PATH=model_rf.pkl
python service.py
```

#### Windows CMD
```cmd
set MODEL_PATH=model_rf.pkl
python service.py
```

#### Windows PowerShell
```powershell
$env:MODEL_PATH="model_rf.pkl"
python service.py
```

**Use case:** Production deployments, Docker containers

### 3. Using Shell Scripts

#### Linux/Mac
```bash
chmod +x run_service.sh
./run_service.sh
```

#### Windows
```cmd
run_service.bat
```

**Use case:** Automated startup scripts

### 4. Using .env File (Development)

While the service doesn't automatically load `.env` files by default, you can use tools like `python-dotenv`:

**Step 1:** Install python-dotenv
```bash
pip install python-dotenv
```

**Step 2:** Create `.env` file
```env
MODEL_PATH=model_rf.pkl
```

**Step 3:** Load it before importing service
```python
from dotenv import load_dotenv
load_dotenv()

from service import app
```

**Use case:** Local development with multiple configurations

## Docker Deployment

### Using Environment Variable in Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Set default model path
ENV MODEL_PATH=model_rf.pkl

# Expose port
EXPOSE 8000

# Run service
CMD ["python", "service.py", "--host", "0.0.0.0", "--port", "8000"]
```

### Using docker-compose.yml

```yaml
version: '3.8'

services:
  fraud-detection-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MODEL_PATH=model_rf.pkl
    volumes:
      - ./models:/app/models
```

Run with:
```bash
docker-compose up
```

## Kubernetes Deployment

### Using ConfigMap

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: fraud-detection-config
data:
  MODEL_PATH: "model_rf.pkl"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: fraud-detection-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: fraud-detection
  template:
    metadata:
      labels:
        app: fraud-detection
    spec:
      containers:
      - name: api
        image: fraud-detection:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: fraud-detection-config
```

## Testing with Environment Variables

### Pytest (Automatic)

Tests automatically set `MODEL_PATH` in `test_fraud_api.py`:

```python
import os
os.environ["MODEL_PATH"] = "model_rf.pkl"
```

Run tests:
```bash
pytest test_fraud_api.py -v
```

### Manual Testing

```bash
# Set environment variable
export MODEL_PATH=model_rf.pkl  # Linux/Mac
set MODEL_PATH=model_rf.pkl     # Windows CMD

# Run test script
python test_env.py
```

## Verification

Check which model path is being used:

```bash
python service.py
```

Output will show:
```
Using model: model_rf.pkl
```

## Best Practices

### Development
- Use `.env` file for local configuration
- Commit `.env.example` (not `.env`) to version control
- Use CLI arguments for quick testing

### Staging/Production
- Use environment variables for configuration
- Store model path in configuration management (e.g., AWS Parameter Store, Azure Key Vault)
- Use container orchestration environment variables (Docker, Kubernetes)

### CI/CD
- Set `MODEL_PATH` in CI/CD pipeline environment variables
- Use different models for different environments:
  - Development: `model_dev.pkl`
  - Staging: `model_staging.pkl`
  - Production: `model_prod.pkl`

## Troubleshooting

### Model not found error

```
FileNotFoundError: Model file not found: model_rf.pkl
```

**Solutions:**
1. Check if model file exists:
   ```bash
   ls -l model_rf.pkl
   ```

2. Verify environment variable is set:
   ```bash
   echo $MODEL_PATH  # Linux/Mac
   echo %MODEL_PATH%  # Windows CMD
   ```

3. Use absolute path:
   ```bash
   export MODEL_PATH=/absolute/path/to/model_rf.pkl
   ```

### Environment variable not working

Make sure to:
1. Set the variable in the same terminal session where you run the service
2. Export the variable (Linux/Mac): `export` not just `MODEL_PATH=...`
3. Use the correct syntax for your shell

### Priority confusion

Remember the priority:
```
CLI argument > Environment variable > Default
```

Example:
```bash
export MODEL_PATH=model_a.pkl
python service.py --model model_b.pkl  # Uses model_b.pkl (CLI wins)
```

## Environment Variables Reference

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `MODEL_PATH` | Path to trained model file | `model_rf.pkl` | No |

Future variables could include:
- `HOST`: Host to bind to
- `PORT`: Port to bind to
- `LOG_LEVEL`: Logging level
- `MAX_WORKERS`: Number of workers

## Example Configurations

### Local Development
```bash
export MODEL_PATH=model_rf.pkl
python service.py --reload
```

### Production (Docker)
```dockerfile
ENV MODEL_PATH=/app/models/production_model.pkl
```

### Testing
```python
os.environ["MODEL_PATH"] = "test_model.pkl"
```

## Summary

✅ **Flexible configuration** - Multiple ways to set model path  
✅ **Clear priority** - CLI > Env var > Default  
✅ **Docker-friendly** - Easy to use in containers  
✅ **CI/CD ready** - Works with automated deployments  
✅ **Secure** - Can use secrets management tools  


