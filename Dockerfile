# Dockerfile for Fraud Detection API
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MODEL_PATH=model_rf.pkl

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY gen_data.py train.py models.py service.py ./

# Generate data and train model during build (for demo purposes)
# In production, you'd mount the model as a volume or download from S3
RUN python gen_data.py --out fake_users.csv --n 8000 --seed 123 && \
    python train.py --data fake_users.csv --out model_rf.pkl --n-estimators 400 --seed 7 && \
    rm fake_users.csv

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/docs', timeout=2)" || exit 1

# Run the service
CMD ["python", "service.py", "--host", "0.0.0.0", "--port", "8000"]


