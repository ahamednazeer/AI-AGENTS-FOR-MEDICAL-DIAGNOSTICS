"""
Module 2: Agent Dispatcher - Orchestrates parallel agent execution
"""
import asyncio
import time
from typing import List, Dict, Any
from dataclasses import dataclass
from app.services.agents import (
    CardiologyAgent,
    NeurologyAgent,
    GastroenterologyAgent,
    GeneralMedicineAgent,
    EmergencyMedicineAgent
)
from app.services.agents.base_agent import AgentResult, BaseSpecialistAgent
from app.services.preprocessor import ProcessedInput, Preprocessor
import logging

logger = logging.getLogger(__name__)


@dataclass
class DispatchResult:
    """Result from the agent dispatcher."""
    request_id: str
    total_processing_time_ms: int
    agent_results: List[AgentResult]
    successful_agents: int
    failed_agents: int
    all_red_flags: List[str]


class AgentDispatcher:
    """
    Module 2: Agent Dispatcher
    
    Responsibilities:
    - Instantiate all specialist agents
    - Run agents in parallel using asyncio
    - Handle timeouts and failures gracefully
    - Collect and return all results
    """
    
    def __init__(self):
        # Initialize all specialist agents
        self.agents: List[BaseSpecialistAgent] = [
            CardiologyAgent(),
            NeurologyAgent(),
            GastroenterologyAgent(),
            GeneralMedicineAgent(),
            EmergencyMedicineAgent()
        ]
        
        self.preprocessor = Preprocessor()
    
    async def dispatch(self, processed_input: ProcessedInput) -> DispatchResult:
        """
        Dispatch the medical report to all specialist agents in parallel.
        
        Args:
            processed_input: Pre-processed medical report data
            
        Returns:
            DispatchResult with all agent outputs
        """
        start_time = time.time()
        
        # Format the input for agents
        formatted_input = self.preprocessor.format_for_agent(processed_input)
        
        # Create tasks for parallel execution
        tasks = [
            self._run_agent_with_timeout(agent, formatted_input)
            for agent in self.agents
        ]
        
        # Run all agents in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        agent_results: List[AgentResult] = []
        successful = 0
        failed = 0
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                # Handle unexpected exceptions
                agent = self.agents[i]
                agent_results.append(AgentResult(
                    agent_name=agent.AGENT_NAME,
                    agent_specialty=agent.SPECIALTY,
                    success=False,
                    diagnoses=[],
                    processing_time_ms=0,
                    error=str(result)
                ))
                failed += 1
            elif isinstance(result, AgentResult):
                agent_results.append(result)
                if result.success:
                    successful += 1
                else:
                    failed += 1
            else:
                failed += 1
        
        total_time = int((time.time() - start_time) * 1000)
        
        # Collect all red flags from agents
        all_red_flags = list(processed_input.red_flags)  # Start with preprocessor flags
        for result in agent_results:
            if result.success:
                for diagnosis in result.diagnoses:
                    all_red_flags.extend(diagnosis.red_flags)
        
        # Deduplicate red flags
        all_red_flags = list(set(all_red_flags))
        
        return DispatchResult(
            request_id=processed_input.request_id,
            total_processing_time_ms=total_time,
            agent_results=agent_results,
            successful_agents=successful,
            failed_agents=failed,
            all_red_flags=all_red_flags
        )
    
    async def _run_agent_with_timeout(
        self,
        agent: BaseSpecialistAgent,
        formatted_input: str,
        timeout: int = 60
    ) -> AgentResult:
        """Run a single agent with timeout handling."""
        try:
            result = await asyncio.wait_for(
                agent.analyze(formatted_input),
                timeout=timeout
            )
            return result
        except asyncio.TimeoutError:
            logger.warning(f"Agent {agent.AGENT_NAME} timed out after {timeout}s")
            return AgentResult(
                agent_name=agent.AGENT_NAME,
                agent_specialty=agent.SPECIALTY,
                success=False,
                diagnoses=[],
                processing_time_ms=timeout * 1000,
                error=f"Agent timed out after {timeout} seconds"
            )
        except Exception as e:
            logger.error(f"Agent {agent.AGENT_NAME} failed: {str(e)}")
            return AgentResult(
                agent_name=agent.AGENT_NAME,
                agent_specialty=agent.SPECIALTY,
                success=False,
                diagnoses=[],
                processing_time_ms=0,
                error=str(e)
            )
    
    def get_agent_names(self) -> List[str]:
        """Get list of all agent names."""
        return [agent.AGENT_NAME for agent in self.agents]
