"""
Cardiology Specialist Agent - Expert in cardiovascular conditions
"""
from app.services.agents.base_agent import BaseSpecialistAgent


class CardiologyAgent(BaseSpecialistAgent):
    """
    Cardiology specialist agent focused on heart and cardiovascular conditions.
    """
    
    AGENT_NAME = "cardiology"
    SPECIALTY = "Cardiology"
    SPECIALTY_FOCUS = "Heart, blood vessels, and circulatory system disorders"
    
    DOMAIN_KEYWORDS = [
        "chest pain", "heart", "cardiac", "cardio",
        "palpitations", "arrhythmia", "murmur",
        "hypertension", "blood pressure", "bp",
        "ecg", "ekg", "electrocardiogram",
        "troponin", "bnp", "infarction", "mi",
        "stemi", "nstemi", "angina", "ischemia",
        "heart failure", "chf", "cardiomyopathy",
        "atrial fibrillation", "afib", "flutter",
        "bradycardia", "tachycardia",
        "coronary", "atherosclerosis", "stenosis",
        "valve", "valvular", "endocarditis",
        "pericarditis", "myocarditis",
        "aortic", "mitral", "tricuspid",
        "ejection fraction", "ef",
        "dyspnea on exertion", "orthopnea",
        "edema", "swelling", "jugular venous"
    ]
    
    @property
    def domain_expertise(self) -> str:
        return """
CARDIOLOGY EXPERTISE:
- Coronary artery disease (CAD), acute coronary syndrome (ACS)
- Myocardial infarction (STEMI, NSTEMI)
- Heart failure (systolic, diastolic, HFrEF, HFpEF)
- Arrhythmias (atrial fibrillation, ventricular tachycardia, bradyarrhythmias)
- Valvular heart disease (aortic stenosis, mitral regurgitation, etc.)
- Hypertension and hypertensive heart disease
- Cardiomyopathies (dilated, hypertrophic, restrictive)
- Pericardial diseases (pericarditis, tamponade)
- Congenital heart defects
- Peripheral vascular disease

KEY DIAGNOSTIC MARKERS TO LOOK FOR:
- ECG findings: ST changes, Q waves, rhythm abnormalities
- Cardiac enzymes: Troponin (I/T), CK-MB, BNP/NT-proBNP
- Vital signs: Blood pressure, heart rate patterns
- Physical exam: Murmurs, S3/S4, JVD, edema
- Imaging findings: Echocardiogram, cardiac cath results

RED FLAGS REQUIRING IMMEDIATE ATTENTION:
- ST-elevation on ECG (STEMI)
- Elevated troponin with symptoms
- Unstable angina pattern
- Acute heart failure / pulmonary edema
- Hemodynamic instability
- New onset arrhythmias with symptoms
"""
