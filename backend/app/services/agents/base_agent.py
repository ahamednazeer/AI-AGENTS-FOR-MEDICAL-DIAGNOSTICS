"""
Base Specialist Agent - Abstract base class for all medical specialist agents
"""
import json
import re
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from app.utils.groq_client import get_groq_client
from app.utils.validators import validate_icd10_code
import logging

logger = logging.getLogger(__name__)


@dataclass
class AgentDiagnosis:
    """Individual diagnosis from an agent."""
    diagnosis_name: str
    icd10_code: Optional[str]
    confidence_score: float
    reasoning: str
    evidence: str
    severity: str
    recommended_tests: List[str]
    red_flags: List[str]


@dataclass
class AgentResult:
    """Complete result from a specialist agent."""
    agent_name: str
    agent_specialty: str
    success: bool
    diagnoses: List[AgentDiagnosis]
    processing_time_ms: int
    error: Optional[str] = None
    raw_response: Optional[str] = None


class BaseSpecialistAgent(ABC):
    """
    Abstract base class for all specialist medical agents.
    
    Each agent:
    - Has a specific medical specialty focus
    - Uses chain-of-thought reasoning
    - Returns structured diagnoses with confidence scores
    - Cites evidence from the input report
    """
    
    # To be overridden by subclasses
    AGENT_NAME: str = "base"
    SPECIALTY: str = "General"
    SPECIALTY_FOCUS: str = ""
    DOMAIN_KEYWORDS: List[str] = []
    
    # Common system prompt template
    SYSTEM_PROMPT_TEMPLATE = '''You are an expert {specialty} physician working as part of a Clinical Decision Support System (CDSS).
Your role is to analyze medical reports and provide accurate diagnostic assessments within your specialty.

SPECIALTY FOCUS: {specialty_focus}

DOMAIN EXPERTISE:
{domain_expertise}

DIAGNOSTIC METHODOLOGY - You MUST follow these steps:
1. EXTRACT: Identify all relevant symptoms, signs, lab values, and clinical findings from the report
2. ANALYZE: Determine which organ systems are affected and how they relate to your specialty
3. DIFFERENTIAL: Generate a ranked list of possible diagnoses
4. EVIDENCE: For each diagnosis, cite specific evidence from the report
5. RULE OUT: Explain why less likely diagnoses were excluded
6. CONFIDENCE: Assign honest confidence scores based on evidence strength

RESPONSE FORMAT - You MUST respond with valid JSON in this exact structure:
{{
    "analysis": {{
        "relevant_findings": ["list of key findings from the report"],
        "organ_systems_involved": ["list of affected systems"],
        "specialty_relevance": "high/medium/low - how relevant is this to your specialty"
    }},
    "diagnoses": [
        {{
            "rank": 1,
            "diagnosis_name": "Full medical diagnosis name",
            "icd10_code": "Valid ICD-10 code (e.g., I21.0)",
            "confidence_score": 0-100,
            "reasoning": "Detailed clinical reasoning explaining WHY this diagnosis fits",
            "evidence": "Specific findings from the report that support this diagnosis",
            "severity": "low/moderate/high/critical",
            "recommended_tests": ["List of recommended follow-up tests"],
            "red_flags": ["Any red flag symptoms identified"]
        }}
    ],
    "differential_considerations": "Brief explanation of other diagnoses considered and why they were ranked lower",
    "limitations": "Any limitations in the analysis due to missing information"
}}

ACCURACY REQUIREMENTS:
- Only suggest diagnoses with clear supporting evidence
- Use ONLY valid ICD-10 codes - if uncertain, omit the code
- Confidence scores must honestly reflect evidence strength:
  * 90-100%: Classic presentation with multiple confirming findings
  * 70-89%: Strong clinical correlation with good supporting evidence
  * 50-69%: Possible diagnosis, needs additional workup
  * <50%: Consider but less likely based on available evidence
- NEVER fabricate evidence - only cite what is in the report
- If the report lacks sufficient information, say so explicitly

CRITICAL SAFETY RULES:
- Always consider life-threatening conditions first
- Flag any emergency findings prominently
- If symptoms suggest something outside your specialty, mention it
- This is a decision SUPPORT tool - never replace physician judgment'''

    def __init__(self):
        self.groq_client = get_groq_client()
    
    @property
    @abstractmethod
    def domain_expertise(self) -> str:
        """Return a description of the agent's domain expertise."""
        pass
    
    def get_system_prompt(self) -> str:
        """Generate the complete system prompt for this agent."""
        return self.SYSTEM_PROMPT_TEMPLATE.format(
            specialty=self.SPECIALTY,
            specialty_focus=self.SPECIALTY_FOCUS,
            domain_expertise=self.domain_expertise
        )
    
    async def analyze(self, formatted_input: str) -> AgentResult:
        """
        Analyze the medical report and return diagnoses.
        
        Args:
            formatted_input: Pre-processed and formatted medical report
            
        Returns:
            AgentResult with diagnoses or error
        """
        start_time = time.time()
        
        try:
            # Call Groq API
            response = await self.groq_client.complete(
                system_prompt=self.get_system_prompt(),
                user_prompt=formatted_input
            )
            
            processing_time = int((time.time() - start_time) * 1000)
            
            if not response["success"]:
                return AgentResult(
                    agent_name=self.AGENT_NAME,
                    agent_specialty=self.SPECIALTY,
                    success=False,
                    diagnoses=[],
                    processing_time_ms=processing_time,
                    error=response["error"]
                )
            
            # Parse the response
            diagnoses = self._parse_response(response["content"])
            
            return AgentResult(
                agent_name=self.AGENT_NAME,
                agent_specialty=self.SPECIALTY,
                success=True,
                diagnoses=diagnoses,
                processing_time_ms=processing_time,
                raw_response=response["content"]
            )
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"Agent {self.AGENT_NAME} error: {str(e)}")
            return AgentResult(
                agent_name=self.AGENT_NAME,
                agent_specialty=self.SPECIALTY,
                success=False,
                diagnoses=[],
                processing_time_ms=processing_time,
                error=str(e)
            )
    
    def _parse_response(self, content: str) -> List[AgentDiagnosis]:
        """Parse the JSON response from the LLM."""
        diagnoses = []
        
        try:
            # Try to extract JSON from the response
            json_match = re.search(r'\{[\s\S]*\}', content)
            if not json_match:
                logger.warning(f"No JSON found in response for {self.AGENT_NAME}")
                return diagnoses
            
            data = json.loads(json_match.group())
            
            # Extract diagnoses from the parsed data
            raw_diagnoses = data.get("diagnoses", [])
            
            for d in raw_diagnoses[:3]:  # Limit to top 3
                # Validate ICD-10 code
                icd_code = d.get("icd10_code")
                if icd_code and not validate_icd10_code(icd_code):
                    logger.warning(f"Invalid ICD-10 code: {icd_code}")
                    icd_code = None
                
                # Validate confidence score
                confidence = float(d.get("confidence_score", 0))
                confidence = max(0, min(100, confidence))  # Clamp to 0-100
                
                # Validate severity
                severity = d.get("severity", "moderate").lower()
                if severity not in ["low", "moderate", "high", "critical"]:
                    severity = "moderate"
                
                diagnosis = AgentDiagnosis(
                    diagnosis_name=d.get("diagnosis_name", "Unknown"),
                    icd10_code=icd_code,
                    confidence_score=confidence,
                    reasoning=d.get("reasoning", ""),
                    evidence=d.get("evidence", ""),
                    severity=severity,
                    recommended_tests=d.get("recommended_tests", []),
                    red_flags=d.get("red_flags", [])
                )
                diagnoses.append(diagnosis)
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error for {self.AGENT_NAME}: {e}")
        except Exception as e:
            logger.error(f"Parse error for {self.AGENT_NAME}: {e}")
        
        return diagnoses
    
    def is_relevant_to_specialty(self, text: str) -> bool:
        """Check if the input text contains keywords relevant to this specialty."""
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in self.DOMAIN_KEYWORDS)
