"""
Output Schemas - Response models for API endpoints
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class DiagnosisResult(BaseModel):
    """Individual diagnosis result."""
    
    rank: int = Field(..., ge=1, le=3, description="Diagnosis rank (1-3)")
    diagnosis_name: str = Field(..., description="Name of the diagnosis")
    icd10_code: Optional[str] = Field(None, description="ICD-10 code")
    confidence_score: float = Field(..., ge=0, le=100, description="Confidence percentage")
    reasoning: str = Field(..., description="Clinical reasoning for this diagnosis")
    evidence: Optional[str] = Field(None, description="Key evidence from the report")
    severity: Optional[str] = Field(None, description="Severity level")
    contributing_agents: List[str] = Field(default=[], description="Agents that suggested this diagnosis")
    agent_consensus: int = Field(default=1, description="Number of agents agreeing")
    recommended_tests: Optional[List[str]] = Field(None, description="Recommended follow-up tests")
    red_flags: Optional[List[str]] = Field(None, description="Red flag symptoms identified")
    
    # NEW: Viva-ready improvements
    recommended_action: Optional[str] = Field(None, description="Recommended clinical action (non-treatment)")
    why_less_likely: Optional[str] = Field(None, description="Explanation of why this is less likely than higher-ranked diagnoses")
    confidence_explanation: str = Field(
        default="Confidence is derived from agent agreement, symptom relevance, and reasoning strength — not a statistical probability.",
        description="Explanation of confidence score calculation"
    )


class SessionResponse(BaseModel):
    """Complete session response with diagnoses."""
    
    session_id: str = Field(..., description="Session identifier")
    status: str = Field(..., description="Session status")
    created_at: datetime = Field(..., description="When the session was created")
    processing_time_ms: Optional[int] = Field(None, description="Processing time in milliseconds")
    
    # Diagnoses
    diagnoses: List[DiagnosisResult] = Field(default=[], description="Top 3 diagnoses")
    
    # Summary
    summary: Optional[str] = Field(None, description="Overall diagnostic summary")
    
    # Warnings and disclaimers
    warnings: Optional[List[str]] = Field(None, description="Important warnings")
    disclaimer: str = Field(
        default="This is a Clinical Decision Support System (CDSS) and does not replace professional medical advice. Always consult with a qualified healthcare provider for proper diagnosis and treatment.",
        description="Medical disclaimer"
    )
    
    # Error info (if failed)
    error_message: Optional[str] = Field(None, description="Error message if processing failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "completed",
                "created_at": "2024-01-12T10:30:00Z",
                "processing_time_ms": 15234,
                "diagnoses": [
                    {
                        "rank": 1,
                        "diagnosis_name": "Acute ST-Elevation Myocardial Infarction (STEMI)",
                        "icd10_code": "I21.0",
                        "confidence_score": 92.5,
                        "reasoning": "Classic presentation with chest pain radiating to left arm, ST-segment elevation in V1-V4, and elevated troponin levels strongly indicate acute STEMI.",
                        "severity": "critical",
                        "contributing_agents": ["cardiology", "emergency", "general"],
                        "agent_consensus": 3,
                        "recommended_tests": ["Repeat ECG", "Serial troponins", "Echocardiogram"],
                        "red_flags": ["ST-segment elevation", "Elevated troponin", "Radiating chest pain"]
                    }
                ],
                "warnings": ["URGENT: Possible cardiac emergency. Immediate medical attention required."],
                "disclaimer": "This is a Clinical Decision Support System..."
            }
        }


class AgentResponse(BaseModel):
    """Response from an individual specialist agent."""
    
    agent_name: str = Field(..., description="Name of the specialist agent")
    agent_specialty: str = Field(..., description="Medical specialty")
    diagnoses: List[DiagnosisResult] = Field(..., description="Diagnoses suggested by this agent")
    processing_time_ms: int = Field(..., description="Agent processing time")
    success: bool = Field(..., description="Whether the agent completed successfully")
    error: Optional[str] = Field(None, description="Error message if agent failed")


class HistoryItem(BaseModel):
    """Single history item for listing."""
    
    session_id: str
    created_at: datetime
    status: str
    top_diagnosis: Optional[str] = None
    confidence: Optional[float] = None


class HistoryResponse(BaseModel):
    """Response for history listing."""
    
    total: int = Field(..., description="Total number of sessions")
    sessions: List[HistoryItem] = Field(..., description="List of session summaries")
