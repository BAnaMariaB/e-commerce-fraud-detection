FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y curl

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY model_service /app/model_service

ENV PYTHONPATH=/app

CMD ["uvicorn", "model_service.app.main:app", "--host", "0.0.0.0", "--port", "8000"]