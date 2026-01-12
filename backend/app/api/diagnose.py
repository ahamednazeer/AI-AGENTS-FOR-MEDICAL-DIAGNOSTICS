"""
Diagnose API - Main diagnosis endpoints
"""
import time
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import Response
from sqlalchemy.orm import Session as DBSession
from typing import Optional
import uuid

from app.database import get_db, init_db
from app.models import Session, Diagnosis
from app.schemas import DiagnoseRequest, DiagnoseResponse, SessionResponse, DiagnosisResult
from app.services.preprocessor import Preprocessor
from app.services.dispatcher import AgentDispatcher
from app.services.normalizer import OutputNormalizer
from app.services.aggregator import DiagnosisAggregator
from app.services.report_generator import ReportGenerator
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/diagnose", tags=["Diagnosis"])

# Service instances
preprocessor = Preprocessor()
dispatcher = AgentDispatcher()
normalizer = OutputNormalizer()
aggregator = DiagnosisAggregator()
report_generator = ReportGenerator()

settings = get_settings()


@router.post("", response_model=DiagnoseResponse)
async def create_diagnosis(
    request: DiagnoseRequest,
    background_tasks: BackgroundTasks,
    db: DBSession = Depends(get_db)
):
    """
    Submit a medical report for AI-powered diagnostic analysis.
    
    The report will be analyzed by 5 specialist AI agents in parallel:
    - Cardiology
    - Neurology
    - Gastroenterology
    - General Medicine
    - Emergency Medicine
    
    Each agent provides independent diagnoses, which are then aggregated
    to produce the top 3 most likely diagnoses with reasoning.
    """
    # Generate session ID
    session_id = str(uuid.uuid4())
    
    # Create session record
    session = Session(
        id=session_id,
        input_text=request.medical_report,
        status="processing",
        save_history=request.save_history
    )
    db.add(session)
    db.commit()
    
    # Start background processing
    background_tasks.add_task(
        process_diagnosis,
        session_id=session_id,
        medical_report=request.medical_report,
        patient_age=request.patient_age,
        patient_gender=request.patient_gender
    )
    
    return DiagnoseResponse(
        session_id=session_id,
        status="processing",
        message="Your medical report is being analyzed by our specialist AI agents. This typically takes 15-30 seconds."
    )


async def process_diagnosis(
    session_id: str,
    medical_report: str,
    patient_age: Optional[int],
    patient_gender: Optional[str]
):
    """Background task to process the diagnosis."""
    from app.database import SessionLocal
    
    db = SessionLocal()
    start_time = time.time()
    
    try:
        # Get session
        session = db.query(Session).filter(Session.id == session_id).first()
        if not session:
            logger.error(f"Session {session_id} not found")
            return
        
        # Module 1: Preprocess input
        logger.info(f"[{session_id}] Starting preprocessing...")
        processed_input = preprocessor.process(
            medical_report=medical_report,
            patient_age=patient_age,
            patient_gender=patient_gender
        )
        
        # Module 2: Dispatch to agents
        logger.info(f"[{session_id}] Dispatching to specialist agents...")
        dispatch_result = await dispatcher.dispatch(processed_input)
        
        # Module 4: Normalize outputs
        logger.info(f"[{session_id}] Normalizing agent outputs...")
        normalization_result = normalizer.normalize(dispatch_result)
        
        # Module 5: Aggregate and rank
        logger.info(f"[{session_id}] Aggregating diagnoses...")
        aggregation_result = aggregator.aggregate(normalization_result)
        
        # Calculate processing time
        processing_time = int((time.time() - start_time) * 1000)
        
        # Save diagnoses to database
        for diag in aggregation_result.top_diagnoses:
            diagnosis = Diagnosis(
                session_id=session_id,
                rank=diag.rank,
                diagnosis_name=diag.diagnosis_name,
                icd10_code=diag.icd10_code,
                confidence_score=diag.final_confidence,
                reasoning=diag.reasoning,
                evidence=diag.evidence,
                severity=diag.severity,
                contributing_agents=diag.contributing_agents,
                agent_consensus=diag.agent_consensus,
                recommended_tests=diag.recommended_tests,
                red_flags=diag.red_flags,
                recommended_action=diag.recommended_action,
                why_less_likely=diag.why_less_likely
            )
            db.add(diagnosis)
        
        # Update session status
        session.status = "completed"
        session.processing_time_ms = str(processing_time)
        db.commit()
        
        logger.info(f"[{session_id}] Processing completed in {processing_time}ms")
        
    except Exception as e:
        logger.error(f"[{session_id}] Processing failed: {str(e)}")
        session = db.query(Session).filter(Session.id == session_id).first()
        if session:
            session.status = "failed"
            session.error_message = str(e)
            db.commit()
    finally:
        db.close()


@router.get("/{session_id}", response_model=SessionResponse)
async def get_diagnosis_result(
    session_id: str,
    db: DBSession = Depends(get_db)
):
    """
    Get the results of a diagnosis session.
    
    Returns the current status and, if completed, the top 3 diagnoses
    with confidence scores, reasoning, and recommendations.
    """
    session = db.query(Session).filter(Session.id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Build response
    diagnoses = []
    summary = None
    warnings = []
    
    if session.status == "completed":
        # Get diagnoses from database
        db_diagnoses = db.query(Diagnosis).filter(
            Diagnosis.session_id == session_id
        ).order_by(Diagnosis.rank).all()
        
        for d in db_diagnoses:
            diagnoses.append(DiagnosisResult(
                rank=d.rank,
                diagnosis_name=d.diagnosis_name,
                icd10_code=d.icd10_code,
                confidence_score=d.confidence_score,
                reasoning=d.reasoning,
                evidence=d.evidence,
                severity=d.severity,
                contributing_agents=d.contributing_agents or [],
                agent_consensus=d.agent_consensus,
                recommended_tests=d.recommended_tests or [],
                red_flags=d.red_flags or [],
                recommended_action=d.recommended_action,
                why_less_likely=d.why_less_likely
            ))
        
        # Generate summary
        if diagnoses:
            primary = diagnoses[0]
            summary = (
                f"Based on analysis by our specialist AI agents, the most likely diagnosis is "
                f"{primary.diagnosis_name} with {primary.confidence_score:.0f}% confidence."
            )
            
            # Add warnings for critical conditions
            if primary.severity == "critical":
                warnings.append(f"⚠️ CRITICAL: {primary.diagnosis_name} may require immediate medical attention.")
            
            if primary.red_flags:
                warnings.append(f"Red flag symptoms identified: {', '.join(primary.red_flags[:3])}")
    
    return SessionResponse(
        session_id=session.id,
        status=session.status,
        created_at=session.created_at,
        processing_time_ms=int(session.processing_time_ms) if session.processing_time_ms else None,
        diagnoses=diagnoses,
        summary=summary,
        warnings=warnings if warnings else None,
        error_message=session.error_message
    )


@router.get("/{session_id}/report")
async def download_report(
    session_id: str,
    db: DBSession = Depends(get_db)
):
    """
    Download a PDF diagnostic report for a completed session.
    """
    session = db.query(Session).filter(Session.id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session.status != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Report not available. Session status: {session.status}"
        )
    
    # Get diagnoses
    db_diagnoses = db.query(Diagnosis).filter(
        Diagnosis.session_id == session_id
    ).order_by(Diagnosis.rank).all()
    
    # Build aggregation result for report generator
    from app.services.aggregator import AggregatedDiagnosis, AggregationResult
    
    top_diagnoses = []
    for d in db_diagnoses:
        top_diagnoses.append(AggregatedDiagnosis(
            rank=d.rank,
            diagnosis_name=d.diagnosis_name,
            icd10_code=d.icd10_code,
            final_confidence=d.confidence_score,
            reasoning=d.reasoning,
            evidence=d.evidence or "",
            severity=d.severity,
            contributing_agents=d.contributing_agents or [],
            agent_consensus=d.agent_consensus,
            recommended_tests=d.recommended_tests or [],
            red_flags=d.red_flags or []
        ))
    
    aggregation_result = AggregationResult(
        request_id=session_id,
        top_diagnoses=top_diagnoses,
        summary=f"AI-generated diagnostic report for session {session_id[:8]}...",
        warnings=["This is a Clinical Decision Support System. Always consult a healthcare provider."],
        total_unique_diagnoses=len(top_diagnoses),
        agent_agreement_score=max(d.agent_consensus for d in top_diagnoses) / 5 if top_diagnoses else 0
    )
    
    # Generate PDF
    pdf_bytes = report_generator.generate_pdf(aggregation_result)
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=diagnostic_report_{session_id[:8]}.pdf"
        }
    )


@router.get("/{session_id}/status")
async def get_session_status(
    session_id: str,
    db: DBSession = Depends(get_db)
):
    """
    Quick endpoint to check session processing status.
    Useful for polling during processing.
    """
    session = db.query(Session).filter(Session.id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session.id,
        "status": session.status,
        "processing_time_ms": int(session.processing_time_ms) if session.processing_time_ms else None,
        "error": session.error_message
    }
