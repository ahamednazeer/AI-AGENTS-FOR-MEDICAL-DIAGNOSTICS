"""
AI-Agents for Medical Diagnostics - Main Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import get_settings
from app.database import init_db
from app.api import diagnose_router, history_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("Starting AI-Agents for Medical Diagnostics...")
    init_db()
    logger.info("Database initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")


# Create FastAPI application
app = FastAPI(
    title="AI-Agents for Medical Diagnostics",
    description="""
    A multi-agent AI diagnostic assistant system where multiple specialist AI agents 
    analyze patient medical reports in parallel, similar to how multiple doctors 
    collaborate in a hospital.
    
    ## Features
    
    - **5 Specialist AI Agents**: Cardiology, Neurology, Gastroenterology, General Medicine, Emergency
    - **Parallel Analysis**: All agents analyze the report simultaneously
    - **Weighted Consensus**: Combines opinions using intelligent voting
    - **Top 3 Diagnoses**: Returns the most likely diagnoses with reasoning
    - **PDF Reports**: Downloadable diagnostic reports
    
    ## ⚠️ Medical Disclaimer
    
    This is a **Clinical Decision Support System (CDSS)**. It does NOT replace 
    professional medical advice, diagnosis, or treatment. Always consult with 
    a qualified healthcare provider.
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "AI-Agents for Medical Diagnostics",
        "version": "1.0.0"
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to AI-Agents for Medical Diagnostics API",
        "documentation": "/docs",
        "version": "1.0.0",
        "disclaimer": "This is a Clinical Decision Support System (CDSS). It does NOT replace professional medical advice."
    }


# Include routers
app.include_router(diagnose_router, prefix=settings.api_v1_prefix)
app.include_router(history_router, prefix=settings.api_v1_prefix)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
