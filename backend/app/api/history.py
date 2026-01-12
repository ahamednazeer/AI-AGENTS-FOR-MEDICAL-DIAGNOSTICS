"""
History API - Session history management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session as DBSession
from sqlalchemy import desc
from datetime import datetime, timedelta
from typing import Optional

from app.database import get_db
from app.models import Session, Diagnosis
from app.schemas.output import HistoryResponse, HistoryItem
from app.config import get_settings

router = APIRouter(prefix="/history", tags=["History"])
settings = get_settings()


@router.get("", response_model=HistoryResponse)
async def get_history(
    limit: int = Query(default=20, le=100, description="Maximum number of sessions to return"),
    offset: int = Query(default=0, ge=0, description="Number of sessions to skip"),
    status: Optional[str] = Query(default=None, description="Filter by status"),
    db: DBSession = Depends(get_db)
):
    """
    Get a list of past diagnostic sessions.
    
    Only returns sessions where save_history was enabled.
    """
    if not settings.enable_history:
        raise HTTPException(
            status_code=403,
            detail="History feature is disabled"
        )
    
    # Build query
    query = db.query(Session).filter(Session.save_history == True)
    
    if status:
        query = query.filter(Session.status == status)
    
    # Get total count
    total = query.count()
    
    # Get sessions with pagination
    sessions = query.order_by(desc(Session.created_at)).offset(offset).limit(limit).all()
    
    # Build response items
    items = []
    for session in sessions:
        # Get top diagnosis if completed
        top_diagnosis = None
        confidence = None
        
        if session.status == "completed":
            diag = db.query(Diagnosis).filter(
                Diagnosis.session_id == session.id,
                Diagnosis.rank == 1
            ).first()
            
            if diag:
                top_diagnosis = diag.diagnosis_name
                confidence = diag.confidence_score
        
        items.append(HistoryItem(
            session_id=session.id,
            created_at=session.created_at,
            status=session.status,
            top_diagnosis=top_diagnosis,
            confidence=confidence
        ))
    
    return HistoryResponse(total=total, sessions=items)


@router.delete("/{session_id}")
async def delete_session(
    session_id: str,
    db: DBSession = Depends(get_db)
):
    """
    Delete a specific session and its diagnoses.
    """
    session = db.query(Session).filter(Session.id == session_id).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Delete session (cascades to diagnoses)
    db.delete(session)
    db.commit()
    
    return {"message": "Session deleted successfully", "session_id": session_id}


@router.delete("")
async def clear_history(
    older_than_days: int = Query(default=30, ge=1, description="Delete sessions older than this many days"),
    db: DBSession = Depends(get_db)
):
    """
    Clear old sessions from history.
    """
    cutoff_date = datetime.utcnow() - timedelta(days=older_than_days)
    
    # Count sessions to delete
    count = db.query(Session).filter(Session.created_at < cutoff_date).count()
    
    # Delete old sessions
    db.query(Session).filter(Session.created_at < cutoff_date).delete()
    db.commit()
    
    return {
        "message": f"Deleted {count} sessions older than {older_than_days} days",
        "deleted_count": count
    }
