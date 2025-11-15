# backend/api/settings.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..database import get_db
from ..database.models import User, UserSettings
from .auth import get_current_user

router = APIRouter(prefix="/settings", tags=["settings"])

class SettingsUpdate(BaseModel):
    # ML Settings
    training_mode: str | None = None
    confidence_threshold: float | None = None
    context_mode: str | None = None
    
    # Transform Preferences
    auto_format_tables: bool | None = None
    code_syntax_highlighting: bool | None = None
    json_pretty_print: bool | None = None
    url_hyperlinks: bool | None = None
    
    # UI Preferences
    dark_mode: bool | None = None
    animations: bool | None = None
    sound_effects: bool | None = None
    
    # Notifications
    notifications_transforms: bool | None = None
    notifications_macros: bool | None = None
    notifications_models: bool | None = None
    
    # Privacy
    save_history: bool | None = None
    usage_analytics: bool | None = None
    cloud_sync: bool | None = None

class SettingsResponse(BaseModel):
    training_mode: str
    confidence_threshold: float
    context_mode: str
    auto_format_tables: bool
    code_syntax_highlighting: bool
    json_pretty_print: bool
    url_hyperlinks: bool
    dark_mode: bool
    animations: bool
    sound_effects: bool
    notifications_transforms: bool
    notifications_macros: bool
    notifications_models: bool
    save_history: bool
    usage_analytics: bool
    cloud_sync: bool
    
    class Config:
        from_attributes = True

@router.get("/", response_model=SettingsResponse)
async def get_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user settings"""
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    
    if not settings:
        # Create default settings if not exists
        settings = UserSettings(user_id=current_user.id)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return settings

@router.put("/", response_model=SettingsResponse)
async def update_settings(
    settings_data: SettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user settings"""
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    
    if not settings:
        settings = UserSettings(user_id=current_user.id)
        db.add(settings)
    
    # Update only provided fields
    update_data = settings_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(settings, field, value)
    
    db.commit()
    db.refresh(settings)
    
    return settings

@router.post("/reset")
async def reset_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Reset settings to default"""
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    
    if settings:
        # Delete and recreate
        db.delete(settings)
        db.commit()
    
    new_settings = UserSettings(user_id=current_user.id)
    db.add(new_settings)
    db.commit()
    db.refresh(new_settings)
    
    return {"message": "Settings reset to default", "settings": new_settings}