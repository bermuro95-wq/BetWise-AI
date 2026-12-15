FROM python:3.12-slim

WORKDIR /app

COPY services/api/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY services/api/app ./app

COPY services/ml-engine/models ./models

ENV PYTHONPATH=/app
ENV BETWISE_MODEL_DIR=/app/models

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
