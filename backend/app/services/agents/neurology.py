"""
Neurology Specialist Agent - Expert in neurological conditions
"""
from app.services.agents.base_agent import BaseSpecialistAgent


class NeurologyAgent(BaseSpecialistAgent):
    """
    Neurology specialist agent focused on brain, spinal cord, and nervous system.
    """
    
    AGENT_NAME = "neurology"
    SPECIALTY = "Neurology"
    SPECIALTY_FOCUS = "Brain, spinal cord, peripheral nerves, and neuromuscular disorders"
    
    DOMAIN_KEYWORDS = [
        "headache", "migraine", "cephalgia",
        "seizure", "epilepsy", "convulsion",
        "stroke", "tia", "cerebrovascular",
        "numbness", "tingling", "paresthesia",
        "weakness", "paralysis", "paresis",
        "tremor", "movement disorder",
        "parkinsons", "parkinson", "dystonia",
        "multiple sclerosis", "ms", "demyelinating",
        "memory", "cognitive", "dementia", "alzheimer",
        "confusion", "altered mental status",
        "dizziness", "vertigo", "ataxia",
        "nerve", "neuropathy", "radiculopathy",
        "mri brain", "ct head", "lumbar puncture",
        "eeg", "emg", "nerve conduction",
        "meningitis", "encephalitis",
        "loss of consciousness", "syncope",
        "vision", "diplopia", "ptosis",
        "speech", "aphasia", "dysarthria",
        "gait", "balance", "coordination"
    ]
    
    @property
    def domain_expertise(self) -> str:
        return """
NEUROLOGY EXPERTISE:
- Cerebrovascular disease (ischemic stroke, hemorrhagic stroke, TIA)
- Headache disorders (migraine, tension-type, cluster, secondary causes)
- Seizure disorders and epilepsy
- Movement disorders (Parkinson's disease, essential tremor, dystonia)
- Demyelinating diseases (Multiple Sclerosis, ADEM, NMO)
- Neurodegenerative diseases (Alzheimer's, ALS, Huntington's)
- Peripheral neuropathies (diabetic, inflammatory, hereditary)
- Neuromuscular disorders (myasthenia gravis, myopathies)
- CNS infections (meningitis, encephalitis)
- Neuro-oncology (brain tumors, metastases)
- Spinal cord disorders (myelopathy, transverse myelitis)

KEY DIAGNOSTIC MARKERS TO LOOK FOR:
- Neurological exam findings: Focal deficits, cranial nerve abnormalities
- Imaging: CT/MRI findings, infarcts, lesions, masses
- CSF analysis: Cell count, protein, glucose, oligoclonal bands
- EEG patterns: Epileptiform activity, encephalopathy
- Nerve studies: EMG/NCS findings

RED FLAGS REQUIRING IMMEDIATE ATTENTION:
- Sudden onset "worst headache of life" (SAH)
- Acute focal neurological deficits (stroke)
- Status epilepticus
- Rapidly declining mental status
- Signs of increased intracranial pressure
- Meningeal signs with fever
- Rapidly progressive weakness (GBS)
"""
