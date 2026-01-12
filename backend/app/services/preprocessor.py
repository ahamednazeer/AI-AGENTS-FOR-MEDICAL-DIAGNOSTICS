"""
Module 1: Preprocessor - Input processing and data acquisition
"""
import re
import hashlib
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from app.utils.validators import sanitize_text


@dataclass
class ProcessedInput:
    """Structured representation of processed medical report."""
    request_id: str
    timestamp: datetime
    original_text: str
    sanitized_text: str
    text_hash: str
    word_count: int
    patient_age: Optional[int]
    patient_gender: Optional[str]
    extracted_symptoms: List[str]
    extracted_values: Dict[str, Any]
    red_flags: List[str]
    metadata: Dict[str, Any]


class Preprocessor:
    """
    Module 1: Input processing and data acquisition.
    
    Responsibilities:
    - Validate and sanitize input
    - Generate unique request ID
    - Extract key medical terms
    - Identify red flag symptoms
    - Structure data for agent processing
    """
    
    # Common symptom patterns to extract
    SYMPTOM_PATTERNS = [
        r'\b(chest pain|chest discomfort)\b',
        r'\b(shortness of breath|dyspnea|breathlessness)\b',
        r'\b(headache|cephalgia)\b',
        r'\b(fever|pyrexia|febrile)\b',
        r'\b(nausea|vomiting|emesis)\b',
        r'\b(dizziness|vertigo|lightheadedness)\b',
        r'\b(fatigue|weakness|lethargy)\b',
        r'\b(abdominal pain|stomach pain|belly pain)\b',
        r'\b(back pain|lumbar pain)\b',
        r'\b(joint pain|arthralgia)\b',
        r'\b(numbness|tingling|paresthesia)\b',
        r'\b(swelling|edema)\b',
        r'\b(cough|coughing)\b',
        r'\b(diarrhea|loose stools)\b',
        r'\b(constipation)\b',
        r'\b(palpitations|racing heart)\b',
        r'\b(weight loss|weight gain)\b',
        r'\b(loss of appetite|anorexia)\b',
        r'\b(blurred vision|vision changes)\b',
        r'\b(hearing loss|tinnitus)\b',
    ]
    
    # Red flag symptoms that need immediate attention
    RED_FLAG_PATTERNS = [
        (r'\b(chest pain).*(radiating|left arm|jaw)\b', 'Possible cardiac event: chest pain with radiation'),
        (r'\b(sudden|severe).*(headache)\b', 'Possible neurological emergency: sudden severe headache'),
        (r'\b(st.?segment|st-?elevation|stemi)\b', 'STEMI indicator detected'),
        (r'\b(unconscious|unresponsive|loss of consciousness)\b', 'Loss of consciousness'),
        (r'\b(difficulty breathing|can\'t breathe|respiratory distress)\b', 'Respiratory emergency'),
        (r'\b(stroke|tia|transient ischemic)\b', 'Stroke/TIA mentioned'),
        (r'\b(seizure|convulsion)\b', 'Seizure activity'),
        (r'\b(suicidal|self.?harm)\b', 'Mental health emergency'),
        (r'\b(blood in stool|melena|hematemesis|vomiting blood)\b', 'GI bleeding'),
        (r'\b(anaphylaxis|allergic reaction.*severe)\b', 'Anaphylaxis risk'),
        (r'\b(troponin).*(elevated|high|positive)\b', 'Elevated cardiac markers'),
    ]
    
    # Vital signs and lab value patterns
    VALUE_PATTERNS = {
        'blood_pressure_systolic': r'(?:bp|blood pressure)[:\s]*(\d{2,3})/\d{2,3}',
        'blood_pressure_diastolic': r'(?:bp|blood pressure)[:\s]*\d{2,3}/(\d{2,3})',
        'heart_rate': r'(?:hr|heart rate|pulse)[:\s]*(\d{2,3})',
        'temperature': r'(?:temp|temperature)[:\s]*(\d{2,3}\.?\d*)',
        'oxygen_saturation': r'(?:spo2|o2 sat|oxygen)[:\s]*(\d{2,3})',
        'glucose': r'(?:glucose|blood sugar)[:\s]*(\d{2,3})',
        'hemoglobin': r'(?:hb|hemoglobin)[:\s]*(\d{1,2}\.?\d*)',
    }
    
    def process(
        self,
        medical_report: str,
        patient_age: Optional[int] = None,
        patient_gender: Optional[str] = None
    ) -> ProcessedInput:
        """
        Process raw medical report input.
        
        Args:
            medical_report: Raw text input from user
            patient_age: Optional patient age
            patient_gender: Optional patient gender
            
        Returns:
            ProcessedInput with all extracted information
        """
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()
        
        # Sanitize text
        sanitized_text = sanitize_text(medical_report)
        
        # Generate hash for deduplication
        text_hash = hashlib.sha256(sanitized_text.encode()).hexdigest()
        
        # Count words
        word_count = len(sanitized_text.split())
        
        # Extract symptoms
        symptoms = self._extract_symptoms(sanitized_text)
        
        # Extract vital signs and lab values
        values = self._extract_values(sanitized_text)
        
        # Identify red flags
        red_flags = self._identify_red_flags(sanitized_text)
        
        # Build metadata
        metadata = {
            'processing_timestamp': timestamp.isoformat(),
            'input_length': len(sanitized_text),
            'symptom_count': len(symptoms),
            'red_flag_count': len(red_flags),
            'has_vitals': bool(values),
        }
        
        return ProcessedInput(
            request_id=request_id,
            timestamp=timestamp,
            original_text=medical_report,
            sanitized_text=sanitized_text,
            text_hash=text_hash,
            word_count=word_count,
            patient_age=patient_age,
            patient_gender=patient_gender,
            extracted_symptoms=symptoms,
            extracted_values=values,
            red_flags=red_flags,
            metadata=metadata
        )
    
    def _extract_symptoms(self, text: str) -> List[str]:
        """Extract mentioned symptoms from text."""
        symptoms = []
        text_lower = text.lower()
        
        for pattern in self.SYMPTOM_PATTERNS:
            matches = re.findall(pattern, text_lower)
            symptoms.extend(matches)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_symptoms = []
        for symptom in symptoms:
            if symptom not in seen:
                seen.add(symptom)
                unique_symptoms.append(symptom)
        
        return unique_symptoms
    
    def _extract_values(self, text: str) -> Dict[str, Any]:
        """Extract vital signs and lab values from text."""
        values = {}
        text_lower = text.lower()
        
        for key, pattern in self.VALUE_PATTERNS.items():
            match = re.search(pattern, text_lower)
            if match:
                try:
                    values[key] = float(match.group(1))
                except (ValueError, IndexError):
                    pass
        
        return values
    
    def _identify_red_flags(self, text: str) -> List[str]:
        """Identify critical red flag symptoms."""
        red_flags = []
        text_lower = text.lower()
        
        for pattern, description in self.RED_FLAG_PATTERNS:
            if re.search(pattern, text_lower):
                red_flags.append(description)
        
        return red_flags
    
    def format_for_agent(self, processed: ProcessedInput) -> str:
        """
        Format processed input for agent consumption.
        Creates a structured prompt with all relevant information.
        """
        sections = [
            "=== MEDICAL REPORT FOR DIAGNOSTIC ANALYSIS ===",
            "",
            "PATIENT INFORMATION:",
            f"- Age: {processed.patient_age if processed.patient_age else 'Not specified'}",
            f"- Gender: {processed.patient_gender if processed.patient_gender else 'Not specified'}",
            "",
        ]
        
        if processed.red_flags:
            sections.extend([
                "⚠️ RED FLAGS IDENTIFIED:",
                *[f"  - {flag}" for flag in processed.red_flags],
                "",
            ])
        
        if processed.extracted_values:
            sections.extend([
                "EXTRACTED VITAL SIGNS / LAB VALUES:",
                *[f"  - {k.replace('_', ' ').title()}: {v}" for k, v in processed.extracted_values.items()],
                "",
            ])
        
        if processed.extracted_symptoms:
            sections.extend([
                "IDENTIFIED SYMPTOMS:",
                *[f"  - {symptom.title()}" for symptom in processed.extracted_symptoms],
                "",
            ])
        
        sections.extend([
            "FULL MEDICAL REPORT:",
            "---",
            processed.sanitized_text,
            "---",
            "",
            "Please analyze this report and provide your diagnostic assessment.",
        ])
        
        return "\n".join(sections)
