# model_service/app/models.py

from sqlalchemy import Column, Integer, Float, String, DateTime
from datetime import datetime
from model_service.app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)

    # Numeric features
    amount = Column(Float, nullable=False)
    account_age_days = Column(Integer, nullable=False)
    shipping_distance_km = Column(Float, nullable=False)
    total_transactions_user = Column(Integer, nullable=False)
    avg_amount_user = Column(Float, nullable=False)
    transaction_hour = Column(Integer, nullable=False)
    transaction_day = Column(Integer, nullable=False)
    amount_ratio = Column(Float, nullable=False)
    promo_used = Column(Integer, nullable=False)
    avs_match = Column(Integer, nullable=False)
    cvv_result = Column(Integer, nullable=False)
    three_ds_flag = Column(Integer, nullable=False)

    # Categorical features
    country = Column(String, nullable=False)
    bin_country = Column(String, nullable=False)
    merchant_category = Column(String, nullable=False)
    channel = Column(String, nullable=False)

    # Model output
    prediction = Column(Integer, nullable=False)
    probability = Column(Float, nullable=False)

    # Metadata (VERY IMPORTANT)
    source = Column(String, nullable=False, default="webapp", index=True)
    model_version = Column(String, default="v1")

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
