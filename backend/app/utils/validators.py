"""
Validators - Input validation and sanitization utilities
"""
import re
from typing import Optional


# Valid ICD-10 code pattern
ICD10_PATTERN = re.compile(r'^[A-Z]\d{2}(\.\d{1,4})?$')


def validate_icd10_code(code: Optional[str]) -> bool:
    """
    Validate an ICD-10 code format.
    
    Format: Letter followed by 2 digits, optionally followed by a decimal and 1-4 digits
    Examples: A00, B01.1, I21.09, M54.123
    """
    if not code:
        return False
    code = code.upper().strip()
    return bool(ICD10_PATTERN.match(code))


def sanitize_text(text: str) -> str:
    """
    Sanitize input text for safe processing.
    - Remove control characters
    - Normalize whitespace
    - Remove HTML/script tags
    """
    # Remove control characters (except newlines and tabs)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Normalize multiple spaces to single space
    text = re.sub(r' +', ' ', text)
    
    # Normalize multiple newlines to double newline
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()


def extract_numeric_value(text: str, unit: str) -> Optional[float]:
    """
    Extract a numeric value followed by a specific unit from text.
    
    Example: extract_numeric_value("BP 120/80 mmHg", "mmHg") -> might return partial match
    """
    pattern = rf'(\d+\.?\d*)\s*{re.escape(unit)}'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


def normalize_diagnosis_name(name: str) -> str:
    """
    Normalize a diagnosis name for comparison and deduplication.
    - Lowercase
    - Remove extra spaces
    - Remove common suffixes
    """
    name = name.lower().strip()
    
    # Remove common suffixes
    suffixes_to_remove = [
        ', unspecified',
        ', nos',
        ' nos',
        ', type unspecified',
        ' (disorder)',
        ' (disease)',
        ' (condition)'
    ]
    
    for suffix in suffixes_to_remove:
        if name.endswith(suffix):
            name = name[:-len(suffix)]
    
    # Normalize spaces
    name = re.sub(r'\s+', ' ', name)
    
    return name


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    Calculate simple similarity between two texts using word overlap.
    Returns a score between 0 and 1.
    """
    words1 = set(normalize_diagnosis_name(text1).split())
    words2 = set(normalize_diagnosis_name(text2).split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union) if union else 0.0
