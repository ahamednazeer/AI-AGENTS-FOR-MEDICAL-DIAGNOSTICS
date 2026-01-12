"""
Module 4: Output Normalizer - Standardizes agent responses
"""
from typing import List, Optional
from dataclasses import dataclass
from app.services.dispatcher import DispatchResult
from app.services.agents.base_agent import AgentDiagnosis, AgentResult
from app.utils.validators import validate_icd10_code, normalize_diagnosis_name
import logging

logger = logging.getLogger(__name__)


@dataclass
class NormalizedDiagnosis:
    """Standardized diagnosis format after normalization."""
    diagnosis_name: str
    normalized_name: str  # For comparison/dedup
    icd10_code: Optional[str]
    confidence_score: float
    reasoning: str
    evidence: str
    severity: str
    recommended_tests: List[str]
    red_flags: List[str]
    source_agent: str
    agent_specialty: str


@dataclass
class NormalizedAgentOutput:
    """Normalized output from a single agent."""
    agent_name: str
    agent_specialty: str
    success: bool
    diagnoses: List[NormalizedDiagnosis]
    processing_time_ms: int
    error: Optional[str]


@dataclass
class NormalizationResult:
    """Complete normalization result."""
    request_id: str
    normalized_outputs: List[NormalizedAgentOutput]
    all_diagnoses: List[NormalizedDiagnosis]
    total_diagnoses: int
    valid_diagnoses: int


class OutputNormalizer:
    """
    Module 4: Output Normalizer
    
    Responsibilities:
    - Parse and validate agent outputs
    - Standardize diagnosis names for comparison
    - Validate ICD-10 codes
    - Normalize confidence scores
    - Filter invalid/malformed responses
    """
    
    # Minimum confidence threshold
    MIN_CONFIDENCE = 10.0
    
    # Severity mapping for standardization
    SEVERITY_MAP = {
        "low": "low",
        "mild": "low",
        "minor": "low",
        "moderate": "moderate",
        "medium": "moderate",
        "high": "high",
        "severe": "high",
        "critical": "critical",
        "emergency": "critical",
        "life-threatening": "critical"
    }
    
    def normalize(self, dispatch_result: DispatchResult) -> NormalizationResult:
        """
        Normalize all agent outputs into a standardized format.
        
        Args:
            dispatch_result: Raw results from agent dispatcher
            
        Returns:
            NormalizationResult with standardized diagnoses
        """
        normalized_outputs: List[NormalizedAgentOutput] = []
        all_diagnoses: List[NormalizedDiagnosis] = []
        valid_count = 0
        
        for agent_result in dispatch_result.agent_results:
            normalized_output = self._normalize_agent_output(agent_result)
            normalized_outputs.append(normalized_output)
            
            # Collect all valid diagnoses
            for diagnosis in normalized_output.diagnoses:
                all_diagnoses.append(diagnosis)
                valid_count += 1
        
        return NormalizationResult(
            request_id=dispatch_result.request_id,
            normalized_outputs=normalized_outputs,
            all_diagnoses=all_diagnoses,
            total_diagnoses=sum(len(ar.diagnoses) for ar in dispatch_result.agent_results),
            valid_diagnoses=valid_count
        )
    
    def _normalize_agent_output(self, agent_result: AgentResult) -> NormalizedAgentOutput:
        """Normalize a single agent's output."""
        normalized_diagnoses: List[NormalizedDiagnosis] = []
        
        if agent_result.success:
            for diagnosis in agent_result.diagnoses:
                normalized = self._normalize_diagnosis(
                    diagnosis,
                    agent_result.agent_name,
                    agent_result.agent_specialty
                )
                if normalized:
                    normalized_diagnoses.append(normalized)
        
        return NormalizedAgentOutput(
            agent_name=agent_result.agent_name,
            agent_specialty=agent_result.agent_specialty,
            success=agent_result.success,
            diagnoses=normalized_diagnoses,
            processing_time_ms=agent_result.processing_time_ms,
            error=agent_result.error
        )
    
    def _normalize_diagnosis(
        self,
        diagnosis: AgentDiagnosis,
        agent_name: str,
        agent_specialty: str
    ) -> Optional[NormalizedDiagnosis]:
        """Normalize a single diagnosis."""
        
        # Validate diagnosis name
        if not diagnosis.diagnosis_name or len(diagnosis.diagnosis_name.strip()) < 3:
            logger.warning(f"Invalid diagnosis name from {agent_name}")
            return None
        
        # Skip very low confidence diagnoses
        if diagnosis.confidence_score < self.MIN_CONFIDENCE:
            logger.info(f"Skipping low confidence diagnosis from {agent_name}: {diagnosis.confidence_score}%")
            return None
        
        # Normalize confidence score (clamp to 0-100)
        confidence = max(0.0, min(100.0, diagnosis.confidence_score))
        
        # Validate and normalize ICD-10 code
        icd_code = None
        if diagnosis.icd10_code:
            code = diagnosis.icd10_code.upper().strip()
            if validate_icd10_code(code):
                icd_code = code
            else:
                logger.warning(f"Invalid ICD-10 code from {agent_name}: {diagnosis.icd10_code}")
        
        # Normalize severity
        severity = self.SEVERITY_MAP.get(
            diagnosis.severity.lower().strip(),
            "moderate"
        )
        
        # Create normalized name for comparison
        normalized_name = normalize_diagnosis_name(diagnosis.diagnosis_name)
        
        # Ensure lists are properly formatted
        recommended_tests = diagnosis.recommended_tests if diagnosis.recommended_tests else []
        red_flags = diagnosis.red_flags if diagnosis.red_flags else []
        
        return NormalizedDiagnosis(
            diagnosis_name=diagnosis.diagnosis_name.strip(),
            normalized_name=normalized_name,
            icd10_code=icd_code,
            confidence_score=confidence,
            reasoning=diagnosis.reasoning.strip() if diagnosis.reasoning else "",
            evidence=diagnosis.evidence.strip() if diagnosis.evidence else "",
            severity=severity,
            recommended_tests=recommended_tests,
            red_flags=red_flags,
            source_agent=agent_name,
            agent_specialty=agent_specialty
        )
