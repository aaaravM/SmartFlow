# backend/database/models.py

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    settings = relationship("UserSettings", back_populates="user", uselist=False)
    transforms = relationship("Transform", back_populates="user")
    sessions = relationship("Session", back_populates="user")

class UserSettings(Base):
    __tablename__ = "user_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    # ML Settings
    training_mode = Column(String, default="light")  # light, balanced, heavy
    confidence_threshold = Column(Float, default=0.8)
    context_mode = Column(String, default="active")  # passive, active, aggressive
    
    # Transform Preferences
    auto_format_tables = Column(Boolean, default=True)
    code_syntax_highlighting = Column(Boolean, default=True)
    json_pretty_print = Column(Boolean, default=True)
    url_hyperlinks = Column(Boolean, default=True)
    
    # UI Preferences
    dark_mode = Column(Boolean, default=True)
    animations = Column(Boolean, default=True)
    sound_effects = Column(Boolean, default=False)
    
    # Notifications
    notifications_transforms = Column(Boolean, default=True)
    notifications_macros = Column(Boolean, default=True)
    notifications_models = Column(Boolean, default=True)
    
    # Privacy
    save_history = Column(Boolean, default=True)
    usage_analytics = Column(Boolean, default=False)
    cloud_sync = Column(Boolean, default=False)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="settings")

class Transform(Base):
    __tablename__ = "transforms"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    content_type = Column(String, nullable=False)  # table, code, json, url, text
    target_app = Column(String, nullable=False)    # email, document, chat, ide
    transform_type = Column(String, nullable=False) # HTML Table, Markdown, etc.
    
    original_content = Column(Text)
    transformed_content = Column(Text)
    
    confidence = Column(Float)
    ml_version = Column(String)  # Model version used
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="transforms")

class Session(Base):
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    access_token = Column(String, unique=True, index=True)
    refresh_token = Column(String, unique=True, index=True)
    
    device_info = Column(JSON)  # OS, browser, etc.
    ip_address = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    is_active = Column(Boolean, default=True)
    
    # Relationships
    user = relationship("User", back_populates="sessions")

class MLMetric(Base):
    __tablename__ = "ml_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    
    model_name = Column(String, nullable=False)  # content_classifier, context_detector
    model_version = Column(String, nullable=False)
    
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    inference_time_ms = Column(Float)
    
    total_predictions = Column(Integer, default=0)
    correct_predictions = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)