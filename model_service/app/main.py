from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
import pandas as pd
import joblib
from datetime import datetime
from contextlib import asynccontextmanager
import os

from model_service.app.database import get_db, engine, Base
from model_service.app.schemas import (
    PredictionRequest,
    PredictResponse,
    PastPredictionResponse,
    BatchPredictRequest,
    BatchPredictResponse,
)
from model_service.app.crud import save_prediction, get_predictions


model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    MODEL_PATH = os.getenv("MODEL_PATH")
    if not MODEL_PATH:
        raise ValueError("MODEL_PATH not set")
    model = joblib.load(MODEL_PATH)
    Base.metadata.create_all(bind=engine)
    print("Model loaded & DB ready")
    yield


app = FastAPI(title="Fraud Detection API", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "healthy"}


def process_prediction(data: dict):
    if data["avg_amount_user"] == 0:
        data["amount_ratio"] = 0.0
    else:
        data["amount_ratio"] = data["amount"] / data["avg_amount_user"]

    df = pd.DataFrame([data])
    probability = float(model.predict_proba(df)[0][1])
    prediction = int(probability >= 0.5)
    return prediction, probability, data


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictionRequest, db: Session = Depends(get_db)):
    if not request.features:
        raise HTTPException(status_code=400, detail="No features provided")

    results = []
    for item in request.features:
        data = item.dict()
        try:
            prediction, probability, processed_data = process_prediction(data)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

        record = {
            **processed_data,
            "prediction": prediction,
            "probability": probability,
            "source": request.source,
            "model_version": "v1",
            "created_at": datetime.utcnow(),
        }
        save_prediction(db, record)
        results.append({
            "prediction": prediction,
            "probability": probability,
        })

    return {
        "count": len(results),
        "results": results,
    }


@app.post("/predict/batch", response_model=BatchPredictResponse)
def predict_batch(request: BatchPredictRequest, db: Session = Depends(get_db)):
    if not request.features:
        raise HTTPException(status_code=400, detail="No features provided")

    results = []
    errors = []

    for idx, item in enumerate(request.features):
        data = item.dict()
        try:
            prediction, probability, processed_data = process_prediction(data)
        except Exception as e:
            errors.append({"index": idx, "error": str(e)})
            continue

        record = {
            **processed_data,
            "prediction": prediction,
            "probability": probability,
            "source": request.source,
            "model_version": "v1",
            "created_at": datetime.utcnow(),
        }
        save_prediction(db, record)
        results.append({
            "index": idx,
            "prediction": prediction,
            "probability": probability,
        })

    fraud_count = sum(1 for r in results if r["prediction"] == 1)

    return {
        "count": len(results),
        "fraud_count": fraud_count,
        "error_count": len(errors),
        "errors": errors,
        "results": results,
    }


@app.get("/past-predictions", response_model=PastPredictionResponse)
def past_predictions(
    limit: int = 50,
    source: str = "all",
    start_date: str = None,
    end_date: str = None,
    db: Session = Depends(get_db),
):
    records = get_predictions(
        db=db,
        limit=limit,
        source=source,
        start_date=start_date,
        end_date=end_date,
    )
    return {
        "count": len(records),
        "results": [
            {
                "id": r.id,
                "amount": r.amount,
                "account_age_days": r.account_age_days,
                "shipping_distance_km": r.shipping_distance_km,
                "total_transactions_user": r.total_transactions_user,
                "avg_amount_user": r.avg_amount_user,
                "transaction_hour": r.transaction_hour,
                "transaction_day": r.transaction_day,
                "promo_used": r.promo_used,
                "avs_match": r.avs_match,
                "three_ds_flag": r.three_ds_flag,
                "cvv_result": r.cvv_result,
                "country": r.country,
                "bin_country": r.bin_country,
                "merchant_category": r.merchant_category,
                "channel": r.channel,
                "prediction": r.prediction,
                "probability": r.probability,
                "source": r.source,
                "model_version": r.model_version,
                "created_at": r.created_at,
            }
            for r in records
        ],
    }


@app.get("/health_db")
def health_db(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        db_status = "unhealthy"

    return {
        "status": "healthy",
        "postgres": db_status,
    }
