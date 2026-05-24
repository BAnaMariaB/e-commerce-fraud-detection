from pydantic import BaseModel
from typing import List
from datetime import datetime


class Transaction(BaseModel):
    amount: float
    account_age_days: int
    shipping_distance_km: float
    total_transactions_user: int
    avg_amount_user: float
    transaction_hour: int
    transaction_day: int
    promo_used: int
    avs_match: int
    three_ds_flag: int
    cvv_result: int
    country: str
    bin_country: str
    merchant_category: str
    channel: str


class PredictionRequest(BaseModel):
    features: List[Transaction]
    source: str = "webapp"


class PredictionResponse(BaseModel):
    prediction: int
    probability: float


class PredictResponse(BaseModel):
    count: int
    results: List[PredictionResponse]


class PastPrediction(BaseModel):
    id: int
    amount: float
    account_age_days: int
    shipping_distance_km: float
    total_transactions_user: int
    avg_amount_user: float
    transaction_hour: int
    transaction_day: int
    promo_used: int
    avs_match: int
    three_ds_flag: int
    cvv_result: int
    country: str
    bin_country: str
    merchant_category: str
    channel: str
    prediction: int
    probability: float
    source: str
    model_version: str
    created_at: datetime


class PastPredictionResponse(BaseModel):
    count: int
    results: List[PastPrediction]


class BatchPredictRequest(BaseModel):
    features: List[Transaction]
    source: str = "webapp"


class BatchResultItem(BaseModel):
    index: int
    prediction: int
    probability: float


class BatchErrorItem(BaseModel):
    index: int
    error: str


class BatchPredictResponse(BaseModel):
    count: int
    fraud_count: int
    error_count: int
    errors: List[BatchErrorItem]
    results: List[BatchResultItem]
