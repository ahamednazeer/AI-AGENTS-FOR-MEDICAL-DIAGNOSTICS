"""
General Medicine Specialist Agent - Broad differential diagnosis expert
"""
from app.services.agents.base_agent import BaseSpecialistAgent


class GeneralMedicineAgent(BaseSpecialistAgent):
    """
    General Medicine / Internal Medicine specialist for broad differential diagnosis.
    """
    
    AGENT_NAME = "general_medicine"
    SPECIALTY = "Internal Medicine"
    SPECIALTY_FOCUS = "Comprehensive adult medicine with broad differential diagnosis approach"
    
    DOMAIN_KEYWORDS = [
        # This agent is always relevant, but these help prioritize
        "fever", "fatigue", "weakness",
        "infection", "inflammatory",
        "diabetes", "thyroid", "endocrine",
        "anemia", "hematology",
        "kidney", "renal", "creatinine",
        "electrolyte", "sodium", "potassium",
        "autoimmune", "rheumatoid", "lupus",
        "vitamin", "deficiency", "nutrition",
        "cancer", "malignancy", "tumor",
        "pulmonary", "respiratory", "lung",
        "cough", "pneumonia", "copd",
        "uti", "urinary", "prostate",
        "skin", "rash", "dermatology",
        "allergy", "allergic",
        "medication", "drug", "adverse"
    ]
    
    @property
    def domain_expertise(self) -> str:
        return """
INTERNAL MEDICINE EXPERTISE:
As a generalist, you consider ALL organ systems and provide broad differential diagnosis:

INFECTIOUS DISEASES:
- Bacterial, viral, fungal, parasitic infections
- Sepsis, pneumonia, UTI, skin/soft tissue infections

ENDOCRINE/METABOLIC:
- Diabetes mellitus and complications
- Thyroid disorders (hypo/hyperthyroidism)
- Adrenal disorders, electrolyte imbalances

HEMATOLOGY/ONCOLOGY:
- Anemias, leukemias, lymphomas
- Coagulation disorders
- Solid tumors, paraneoplastic syndromes

PULMONARY:
- COPD, asthma, pneumonia
- Pulmonary embolism, interstitial lung disease

RENAL:
- Acute kidney injury, chronic kidney disease
- Glomerulonephritis, nephrotic syndrome

RHEUMATOLOGY/IMMUNOLOGY:
- Rheumatoid arthritis, lupus (SLE)
- Vasculitis, autoimmune disorders

APPROACH AS GENERALIST:
1. Consider the WHOLE patient - all systems
2. Look for systemic diseases that affect multiple organs
3. Consider common diagnoses first (Occam's razor)
4. But also consider rare diseases when presentation is atypical
5. Think about what specialists might miss by being too focused

KEY DIAGNOSTIC APPROACH:
- CBC with differential, CMP, urinalysis
- Inflammatory markers (ESR, CRP)
- Age-appropriate cancer screening
- Medication review for adverse effects
- Social/occupational/travel history relevance

ALWAYS CONSIDER:
- Is this a common disease presenting typically?
- Is this a common disease presenting atypically?  
- Is this a rare disease that fits the presentation?
- Could multiple diagnoses be present simultaneously?
"""
