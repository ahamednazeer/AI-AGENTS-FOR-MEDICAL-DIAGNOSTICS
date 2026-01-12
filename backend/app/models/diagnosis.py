"""
Diagnosis Model - Stores individual diagnoses with reasoning
"""
from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Diagnosis(Base):
    """
    Represents a single diagnosis result.
    Each session can have multiple diagnoses (top 3).
    """
    __tablename__ = "diagnoses"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("sessions.id"), nullable=False, index=True)
    
    # Diagnosis details
    rank = Column(Integer, nullable=False)  # 1, 2, or 3
    diagnosis_name = Column(String(255), nullable=False)
    icd10_code = Column(String(20), nullable=True)  # ICD-10 code
    
    # Confidence and reasoning
    confidence_score = Column(Float, nullable=False)  # 0.0 to 100.0
    reasoning = Column(Text, nullable=False)
    evidence = Column(Text, nullable=True)  # Key findings from the report
    
    # Agent information
    contributing_agents = Column(JSON, nullable=True)  # List of agents that suggested this
    agent_consensus = Column(Integer, default=1)  # Number of agents agreeing
    
    # Additional clinical info
    severity = Column(String(20), nullable=True)  # low, moderate, high, critical
    recommended_tests = Column(JSON, nullable=True)  # List of recommended follow-up tests
    red_flags = Column(JSON, nullable=True)  # Any red flag symptoms identified
    
    # NEW: Viva-ready improvements
    recommended_action = Column(Text, nullable=True)  # Clinical action recommendation
    why_less_likely = Column(Text, nullable=True)  # Explanation for lower-ranked diagnoses
    
    # Relationship
    session = relationship("Session", back_populates="diagnoses")
    
    def __repr__(self):
        return f"<Diagnosis(rank={self.rank}, name={self.diagnosis_name}, confidence={self.confidence_score})>"
