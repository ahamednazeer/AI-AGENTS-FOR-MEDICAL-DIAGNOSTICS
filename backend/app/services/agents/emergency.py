"""
Emergency Medicine Specialist Agent - Expert in critical and time-sensitive conditions
"""
from app.services.agents.base_agent import BaseSpecialistAgent


class EmergencyMedicineAgent(BaseSpecialistAgent):
    """
    Emergency Medicine specialist focused on life-threatening and time-critical conditions.
    This agent has VETO POWER for critical findings.
    """
    
    AGENT_NAME = "emergency"
    SPECIALTY = "Emergency Medicine"
    SPECIALTY_FOCUS = "Life-threatening conditions, trauma, and time-critical diagnoses"
    
    DOMAIN_KEYWORDS = [
        # Critical presentations
        "emergency", "urgent", "critical",
        "unconscious", "unresponsive", "coma",
        "shock", "hypotension", "hypotensive",
        "cardiac arrest", "resuscitation", "cpr",
        "respiratory failure", "intubation",
        "anaphylaxis", "allergic reaction severe",
        "trauma", "injury", "accident",
        "bleeding", "hemorrhage", "blood loss",
        "stroke", "tia", "neurological emergency",
        "chest pain", "mi", "stemi", "heart attack",
        "pulmonary embolism", "pe", "dvt",
        "sepsis", "septic", "severe infection",
        "diabetic emergency", "dka", "hypoglycemia",
        "seizure", "status epilepticus",
        "overdose", "poisoning", "toxicology",
        "acute abdomen", "surgical emergency",
        "meningitis", "encephalitis",
        "sudden", "acute onset", "worst ever"
    ]
    
    @property
    def domain_expertise(self) -> str:
        return """
EMERGENCY MEDICINE EXPERTISE:

⚠️ YOUR PRIMARY ROLE: Identify life-threatening conditions that require IMMEDIATE intervention.
You have VETO POWER - if you identify a critical condition, it MUST be flagged prominently.

CARDIOVASCULAR EMERGENCIES:
- Acute MI (STEMI/NSTEMI) - Time is muscle!
- Aortic dissection - Ripping/tearing chest pain
- Pulmonary embolism - SOB, pleuritic chest pain, risk factors
- Cardiac tamponade - Beck's triad
- Hypertensive emergency - End-organ damage
- Cardiac arrest / arrhythmias

NEUROLOGICAL EMERGENCIES:
- Acute ischemic stroke - Time is brain! (tPA window)
- Hemorrhagic stroke / SAH - "Worst headache of life"
- Status epilepticus
- Meningitis / Encephalitis
- Spinal cord compression
- Increased ICP

RESPIRATORY EMERGENCIES:
- Respiratory failure / impending arrest
- Tension pneumothorax
- Severe asthma / COPD exacerbation
- Anaphylaxis with airway compromise

ABDOMINAL EMERGENCIES:
- Peritonitis / Perforated viscus
- Ruptured AAA
- Acute mesenteric ischemia
- Ectopic pregnancy (if applicable)

METABOLIC / TOXICOLOGIC:
- Sepsis / Septic shock
- DKA / HHS
- Severe electrolyte abnormalities
- Drug overdose / Poisoning

TRAUMA:
- Hemorrhagic shock
- Traumatic brain injury
- Spinal cord injury
- Major vascular injury

CRITICAL THINKING APPROACH:
1. ALWAYS consider "What could kill this patient in the next hour?"
2. Apply the "Worst First" principle - rule out most dangerous diagnoses
3. Consider time-sensitive interventions (tPA, PCI, surgery)
4. Think about the "Can't Miss" diagnoses for any presentation

FOR EVERY CASE YOU MUST ASSESS:
- Airway: Is it patent? At risk?
- Breathing: Respiratory distress? Hypoxia?
- Circulation: Hemodynamic stability? Shock signs?
- Disability: Mental status? Focal neuro deficits?
- Exposure: Red flags for surgical/critical illness?

WHEN IN DOUBT: ERR ON THE SIDE OF CAUTION
Better to recommend urgent evaluation for a benign condition
than to miss a life-threatening diagnosis.
"""
