"""
Input Schemas - Request validation for API endpoints
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re


class DiagnoseRequest(BaseModel):
    """Request schema for diagnosis endpoint."""
    
    medical_report: str = Field(
        ...,
        min_length=50,
        max_length=10000,
        description="The medical report text to analyze"
    )
    save_history: bool = Field(
        default=True,
        description="Whether to save this session in history"
    )
    patient_age: Optional[int] = Field(
        default=None,
        ge=0,
        le=150,
        description="Patient age for age-specific analysis"
    )
    patient_gender: Optional[str] = Field(
        default=None,
        pattern="^(male|female|other)$",
        description="Patient gender for gender-specific analysis"
    )
    
    @field_validator('medical_report')
    @classmethod
    def validate_medical_report(cls, v: str) -> str:
        """Validate and sanitize medical report text."""
        # Remove excessive whitespace
        v = re.sub(r'\s+', ' ', v).strip()
        
        # Check for meaningful content (not just repeated characters)
        unique_chars = len(set(v.lower()))
        if unique_chars < 10:
            raise ValueError("Medical report must contain meaningful content")
        
        # Check for minimum word count
        words = v.split()
        if len(words) < 10:
            raise ValueError("Medical report must contain at least 10 words")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "medical_report": "Patient presents with persistent chest pain radiating to left arm, shortness of breath, and elevated troponin levels. Blood pressure 150/95 mmHg. ECG shows ST-segment elevation in leads V1-V4. History of hypertension and diabetes mellitus type 2.",
                "save_history": True,
                "patient_age": 55,
                "patient_gender": "male"
            }
        }


class DiagnoseResponse(BaseModel):
    """Initial response when diagnosis is submitted."""
    
    session_id: str = Field(..., description="Unique session identifier")
    status: str = Field(..., description="Current processing status")
    message: str = Field(..., description="Status message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "processing",
                "message": "Your medical report is being analyzed by our specialist AI agents"
            }
        }
