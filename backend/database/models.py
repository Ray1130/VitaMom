"""
Database Models using SQLAlchemy ORM
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class Mother(Base):
    """Mother/pregnant woman record"""
    __tablename__ = "mothers"
    
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    weeks_pregnant = Column(Integer)
    previous_complications = Column(Boolean, default=False)
    distance_to_clinic = Column(Float)  # km
    
    # Risk assessment
    current_risk_score = Column(Float, default=0.5)
    risk_level = Column(String, default="MEDIUM")  # HIGH, MEDIUM, LOW
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    clinic_id = Column(Integer, nullable=True)
    
    # Relationships
    symptoms = relationship("Symptom", back_populates="mother", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="mother", cascade="all, delete-orphan")
    visits = relationship("Visit", back_populates="mother", cascade="all, delete-orphan")

class Symptom(Base):
    """Reported symptoms from SMS/IVR"""
    __tablename__ = "symptoms"
    
    id = Column(Integer, primary_key=True, index=True)
    mother_id = Column(Integer, ForeignKey("mothers.id"), index=True)
    
    # Symptom flags (matching dataset features)
    bleeding = Column(Boolean, default=False)
    dizziness = Column(Boolean, default=False)
    fever = Column(Boolean, default=False)
    abdominal_pain = Column(Boolean, default=False)
    headache = Column(Boolean, default=False)
    vomiting = Column(Boolean, default=False)
    swelling = Column(Boolean, default=False)
    fatigue = Column(Boolean, default=False)
    
    # Raw data
    raw_message = Column(Text)  # Original SMS/IVR input
    extraction_confidence = Column(Float)  # NLP confidence score
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    mother = relationship("Mother", back_populates="symptoms")

class Alert(Base):
    """High-risk alerts for CHW"""
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    mother_id = Column(Integer, ForeignKey("mothers.id"), index=True)
    
    # Risk information
    risk_score = Column(Float)
    risk_level = Column(String)  # HIGH, MEDIUM, LOW
    priority = Column(String)  # URGENT, HIGH, MEDIUM, LOW, ROUTINE
    
    # Status
    status = Column(String, default="OPEN")  # OPEN, ASSIGNED, RESOLVED
    assigned_to = Column(Integer, nullable=True)  # CHW ID
    
    # Notes
    description = Column(Text)
    resolution_notes = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    
    # Relationships
    mother = relationship("Mother", back_populates="alerts")

class Visit(Base):
    """Recorded clinic visits"""
    __tablename__ = "visits"
    
    id = Column(Integer, primary_key=True, index=True)
    mother_id = Column(Integer, ForeignKey("mothers.id"), index=True)
    
    # Visit details
    visit_type = Column(String)  # "clinic", "home", "follow-up"
    notes = Column(Text)
    outcome = Column(String, nullable=True)  # "normal", "referred", "emergency"
    
    # Metadata
    visit_date = Column(DateTime, default=datetime.utcnow)
    conducted_by = Column(String, nullable=True)  # CHW name
    
    # Relationships
    mother = relationship("Mother", back_populates="visits")

class CHW(Base):
    """Community Health Worker"""
    __tablename__ = "chws"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    phone = Column(String, unique=True)
    clinic_id = Column(Integer, index=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
