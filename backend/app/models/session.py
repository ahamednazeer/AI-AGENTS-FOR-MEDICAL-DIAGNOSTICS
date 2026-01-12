"""
Session Model - Tracks diagnostic sessions
"""
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class Session(Base):
    """
    Represents a diagnostic session.
    Stores the input medical report and session metadata.
    """
    __tablename__ = "sessions"
    
    id = Column(String(36), primary_key=True, index=True)  # UUID
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Input data (can be encrypted)
    input_text = Column(Text, nullable=False)
    input_hash = Column(String(64), nullable=True)  # SHA-256 hash for dedup
    
    # Session status
    status = Column(String(20), default="processing", index=True)
    # Status values: processing, completed, failed
    
    # Processing metadata
    processing_time_ms = Column(String(10), nullable=True)
    error_message = Column(Text, nullable=True)
    
    # User preferences
    save_history = Column(Boolean, default=True)
    
    # Relationships
    diagnoses = relationship("Diagnosis", back_populates="session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Session(id={self.id}, status={self.status})>"
