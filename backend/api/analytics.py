from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List

from ..database import get_db
from ..database.models import User, Transform, MLMetric
from .auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/overview")
async def get_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get overview analytics"""
    
    total_transforms = db.query(Transform).filter(
        Transform.user_id == current_user.id
    ).count()
    
    # Last 7 days
    week_ago = datetime.utcnow() - timedelta(days=7)
    weekly_transforms = db.query(Transform).filter(
        Transform.user_id == current_user.id,
        Transform.created_at >= week_ago
    ).count()
    
    # Most used content types
    content_types = db.query(
        Transform.content_type,
        func.count(Transform.id).label('count')
    ).filter(
        Transform.user_id == current_user.id
    ).group_by(Transform.content_type).all()
    
    # Most used target apps
    target_apps = db.query(
        Transform.target_app,
        func.count(Transform.id).label('count')
    ).filter(
        Transform.user_id == current_user.id
    ).group_by(Transform.target_app).all()
    
    return {
        "total_transforms": total_transforms,
        "weekly_transforms": weekly_transforms,
        "time_saved_hours": round(total_transforms * 30 / 3600, 1),
        "content_types": [{"type": ct[0], "count": ct[1]} for ct in content_types],
        "target_apps": [{"app": ta[0], "count": ta[1]} for ta in target_apps]
    }

@router.get("/timeline")
async def get_timeline(
    days: int = Query(30, ge=1, le=365),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get timeline data"""
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    transforms = db.query(
        func.date(Transform.created_at).label('date'),
        func.count(Transform.id).label('count')
    ).filter(
        Transform.user_id == current_user.id,
        Transform.created_at >= start_date
    ).group_by(func.date(Transform.created_at)).all()
    
    return {
        "data": [{"date": str(t[0]), "count": t[1]} for t in transforms]
    }

@router.get("/ml-metrics")
async def get_ml_metrics(db: Session = Depends(get_db)):
    """Get ML model performance metrics"""
    
    metrics = db.query(MLMetric).order_by(
        MLMetric.model_name, 
        MLMetric.created_at.desc()
    ).all()
    
    latest_metrics = {}
    for metric in metrics:
        if metric.model_name not in latest_metrics:
            latest_metrics[metric.model_name] = {
                "model_name": metric.model_name,
                "accuracy": metric.accuracy,
                "precision": metric.precision,
                "recall": metric.recall,
                "f1_score": metric.f1_score,
                "inference_time_ms": metric.inference_time_ms,
                "total_predictions": metric.total_predictions,
                "updated_at": metric.updated_at
            }
    
    return {"metrics": list(latest_metrics.values())}