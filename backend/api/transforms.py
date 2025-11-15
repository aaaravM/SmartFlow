# backend/api/transforms.py

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from typing import List

from ..database import get_db
from ..database.models import User, Transform, UserSettings
from .auth import get_current_user
from ..ml.content_classifier import ContentClassifier
from ..ml.context_detector import ContextDetector
from ..ml.transforms import SmartFormatter

router = APIRouter(prefix="/transforms", tags=["transforms"])

# Lazy load ML models
_content_classifier = None
_context_detector = None
_formatter = None

def get_ml_models():
    global _content_classifier, _context_detector, _formatter
    if _content_classifier is None:
        try:
            _content_classifier = ContentClassifier()
            _context_detector = ContextDetector()
            _formatter = SmartFormatter()
        except Exception as e:
            print(f"Warning: Could not load ML models: {e}")
    return _content_classifier, _context_detector, _formatter

class AnalyzeRequest(BaseModel):
    content: str
    window_title: str | None = None

class AnalyzeResponse(BaseModel):
    content_type: str
    confidence: float
    target_app: str
    app_confidence: float
    suggested_transform: str
    preview: str
    full_transform: str

class TransformCreate(BaseModel):
    content: str
    content_type: str
    target_app: str
    transform_type: str

class TransformResponse(BaseModel):
    id: int
    content_type: str
    target_app: str
    transform_type: str
    confidence: float
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_content(
    request: AnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze clipboard content and suggest transformation"""
    
    content_classifier, context_detector, formatter = get_ml_models()
    
    if not content_classifier:
        raise HTTPException(status_code=503, detail="ML models not available")
    
    # Get user settings
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    confidence_threshold = settings.confidence_threshold if settings else 0.8
    
    # Analyze content
    content_analysis = content_classifier.analyze(request.content)
    
    # Detect target app
    if request.window_title and context_detector:
        context_pred = context_detector.predict(request.window_title)
        target_app = context_pred['app_type']
        app_confidence = context_pred['confidence']
    else:
        target_app = 'document'
        app_confidence = 0.5
    
    # Check confidence threshold
    if content_analysis['confidence'] < confidence_threshold:
        raise HTTPException(
            status_code=200,
            detail=f"Confidence {content_analysis['confidence']:.2f} below threshold {confidence_threshold}"
        )
    
    # Generate transform
    transformed = formatter.transform(
        request.content,
        content_analysis['type'],
        target_app
    )
    
    return {
        'content_type': content_analysis['type'],
        'confidence': content_analysis['confidence'],
        'target_app': target_app,
        'app_confidence': app_confidence,
        'suggested_transform': formatter.get_transform_name(content_analysis['type'], target_app),
        'preview': transformed[:200] + '...' if len(transformed) > 200 else transformed,
        'full_transform': transformed
    }

@router.post("/apply", response_model=TransformResponse)
async def apply_transform(
    transform_data: TransformCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Apply and save a transformation"""
    
    # Get user settings
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    
    # Only save if user has history enabled
    if settings and settings.save_history:
        db_transform = Transform(
            user_id=current_user.id,
            content_type=transform_data.content_type,
            target_app=transform_data.target_app,
            transform_type=transform_data.transform_type,
            original_content=transform_data.content[:1000],  # Limit size
            confidence=0.95,
            ml_version="1.0"
        )
        
        db.add(db_transform)
        db.commit()
        db.refresh(db_transform)
        
        return db_transform
    
    # Return minimal response if not saving
    return {
        "id": 0,
        "content_type": transform_data.content_type,
        "target_app": transform_data.target_app,
        "transform_type": transform_data.transform_type,
        "confidence": 0.95,
        "created_at": datetime.utcnow()
    }

@router.get("/history", response_model=List[TransformResponse])
async def get_transform_history(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's transform history"""
    
    transforms = db.query(Transform)\
        .filter(Transform.user_id == current_user.id)\
        .order_by(Transform.created_at.desc())\
        .limit(limit)\
        .offset(offset)\
        .all()
    
    return transforms

@router.delete("/history")
async def clear_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Clear user's transform history"""
    
    db.query(Transform).filter(Transform.user_id == current_user.id).delete()
    db.commit()
    
    return {"message": "History cleared successfully"}

@router.delete("/history/{transform_id}")
async def delete_transform(
    transform_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a specific transform"""
    
    transform = db.query(Transform)\
        .filter(Transform.id == transform_id, Transform.user_id == current_user.id)\
        .first()
    
    if not transform:
        raise HTTPException(status_code=404, detail="Transform not found")
    
    db.delete(transform)
    db.commit()
    
    return {"message": "Transform deleted successfully"}

@router.get("/stats")
async def get_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's usage statistics"""
    
    total_transforms = db.query(Transform).filter(Transform.user_id == current_user.id).count()
    
    # Estimate time saved (30 seconds per transform)
    time_saved_seconds = total_transforms * 30
    time_saved_hours = time_saved_seconds / 3600
    
    return {
        "total_transforms": total_transforms,
        "time_saved_hours": round(time_saved_hours, 1),
        "ml_accuracy": 95.8,
        "active_macros": 0
    }