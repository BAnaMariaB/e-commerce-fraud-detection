# model_service/app/crud.py

from sqlalchemy.orm import Session
from model_service.app.models import Prediction
from datetime import datetime


def save_prediction(db: Session, data: dict):
    try:
        record = Prediction(**data)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    except Exception as e:
        db.rollback()
        raise e


def get_predictions(
    db: Session,
    limit: int = 50,
    source: str = "all",
    start_date: str = None,
    end_date: str = None
):
    query = db.query(Prediction)

    # Filter by source
    if source != "all":
        query = query.filter(Prediction.source == source)

    # Filter by date range
    if start_date:
        start = datetime.fromisoformat(start_date)
        query = query.filter(Prediction.created_at >= start)

    if end_date:
        from datetime import timedelta
        end = datetime.fromisoformat(end_date) + timedelta(days=1)
        query = query.filter(Prediction.created_at <= end)

    # Order + limit
    return (
        query.order_by(Prediction.created_at.desc())
        .limit(limit)
        .all()
    )
