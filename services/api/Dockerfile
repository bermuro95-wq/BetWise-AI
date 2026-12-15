
FROM python:3.12-slim

WORKDIR /app

# Install Python dependencies
COPY services/api/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

# Copy FastAPI application
COPY services/api/app ./app

# Copy trained machine learning models
COPY services/ml-engine/models ./models

# Configure application paths
ENV PYTHONPATH=/app
ENV BETWISE_MODEL_DIR=/app/models

# Render web service port
EXPOSE 10000

# Start FastAPI using Render's assigned port
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
