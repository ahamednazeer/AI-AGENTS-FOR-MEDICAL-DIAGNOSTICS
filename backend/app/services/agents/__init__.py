"""
AI-Agents for Medical Diagnostics - Specialist Agents Package
"""
from app.services.agents.base_agent import BaseSpecialistAgent
from app.services.agents.cardiology import CardiologyAgent
from app.services.agents.neurology import NeurologyAgent
from app.services.agents.gastro import GastroenterologyAgent
from app.services.agents.general import GeneralMedicineAgent
from app.services.agents.emergency import EmergencyMedicineAgent

__all__ = [
    "BaseSpecialistAgent",
    "CardiologyAgent",
    "NeurologyAgent",
    "GastroenterologyAgent",
    "GeneralMedicineAgent",
    "EmergencyMedicineAgent"
]
