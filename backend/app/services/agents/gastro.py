"""
Gastroenterology Specialist Agent - Expert in digestive system conditions
"""
from app.services.agents.base_agent import BaseSpecialistAgent


class GastroenterologyAgent(BaseSpecialistAgent):
    """
    Gastroenterology specialist agent focused on digestive system disorders.
    """
    
    AGENT_NAME = "gastroenterology"
    SPECIALTY = "Gastroenterology"
    SPECIALTY_FOCUS = "Digestive system including esophagus, stomach, intestines, liver, pancreas, and gallbladder"
    
    DOMAIN_KEYWORDS = [
        "abdominal pain", "stomach pain", "belly pain",
        "nausea", "vomiting", "emesis",
        "diarrhea", "constipation", "bowel",
        "heartburn", "acid reflux", "gerd",
        "dysphagia", "swallowing", "esophagus",
        "gastritis", "ulcer", "peptic",
        "liver", "hepatitis", "cirrhosis", "jaundice",
        "gallbladder", "cholecystitis", "gallstone",
        "pancreas", "pancreatitis", "pancreatic",
        "colonoscopy", "endoscopy", "gi bleed",
        "blood in stool", "melena", "hematochezia",
        "crohns", "colitis", "ibd", "ibs",
        "celiac", "malabsorption",
        "ascites", "varices", "portal hypertension",
        "alt", "ast", "bilirubin", "albumin",
        "lipase", "amylase",
        "bloating", "gas", "flatulence",
        "weight loss", "appetite", "anorexia",
        "hematemesis", "coffee ground"
    ]
    
    @property
    def domain_expertise(self) -> str:
        return """
GASTROENTEROLOGY EXPERTISE:
- Esophageal disorders (GERD, Barrett's esophagus, esophageal cancer, achalasia)
- Gastric disorders (peptic ulcer disease, gastritis, H. pylori, gastric cancer)
- Small bowel disorders (celiac disease, Crohn's disease, small bowel obstruction)
- Large bowel disorders (ulcerative colitis, diverticular disease, colorectal cancer)
- Liver diseases (hepatitis A/B/C, alcoholic liver disease, NAFLD, cirrhosis, HCC)
- Biliary disorders (cholelithiasis, cholecystitis, cholangitis, biliary strictures)
- Pancreatic disorders (acute/chronic pancreatitis, pancreatic cancer)
- Functional GI disorders (IBS, functional dyspepsia)
- GI bleeding (upper and lower, occult blood loss)
- Motility disorders

KEY DIAGNOSTIC MARKERS TO LOOK FOR:
- Laboratory: LFTs (ALT, AST, ALP, bilirubin), lipase, amylase, albumin
- Stool studies: Occult blood, calprotectin, infectious workup
- Imaging: Abdominal CT, ultrasound, MRCP findings
- Endoscopy findings: Ulcers, masses, inflammation, varices
- Physical exam: Hepatomegaly, ascites, Murphy's sign

RED FLAGS REQUIRING IMMEDIATE ATTENTION:
- Acute GI bleeding (hematemesis, melena, hematochezia)
- Acute abdomen / peritoneal signs
- Acute pancreatitis with systemic symptoms
- Acute liver failure / encephalopathy
- Ascending cholangitis (Charcot's triad)
- Bowel obstruction with signs of strangulation
- Unintentional significant weight loss with GI symptoms
"""
