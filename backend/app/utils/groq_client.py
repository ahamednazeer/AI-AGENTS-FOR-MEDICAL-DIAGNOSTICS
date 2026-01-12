"""
Groq API Client - Wrapper for Groq LLM interactions
"""
import asyncio
from typing import Optional, Dict, Any, List
from groq import Groq, AsyncGroq
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()


class GroqClient:
    """
    Wrapper for Groq API with retry logic and error handling.
    Optimized for medical diagnostic accuracy with reasoning models.
    """
    
    def __init__(self):
        self.api_key = settings.groq_api_key
        self.model = settings.groq_model
        self.temperature = settings.groq_temperature
        self.max_tokens = settings.groq_max_tokens
        self.timeout = settings.groq_timeout
        self.max_retries = settings.max_retries
        
        # Reasoning model configuration
        self.reasoning_effort = settings.groq_reasoning_effort
        self.reasoning_format = settings.groq_reasoning_format
        self.is_reasoning_model = self.model.startswith("openai/gpt-oss") or self.model.startswith("qwen")
        
        # Initialize async client
        self._async_client: Optional[AsyncGroq] = None
    
    @property
    def async_client(self) -> AsyncGroq:
        """Lazy initialization of async client."""
        if self._async_client is None:
            self._async_client = AsyncGroq(api_key=self.api_key)
        return self._async_client
    
    async def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        retry_with_lower_temp: bool = True
    ) -> Dict[str, Any]:
        """
        Send a completion request to Groq API with retry logic.
        
        Args:
            system_prompt: The system message defining agent behavior
            user_prompt: The user's input (medical report)
            temperature: Override default temperature
            max_tokens: Override default max tokens
            retry_with_lower_temp: If True, retry with 0 temperature on uncertainty
            
        Returns:
            Dict with 'success', 'content', 'usage', 'error' keys
        """
        temp = temperature if temperature is not None else self.temperature
        tokens = max_tokens if max_tokens is not None else self.max_tokens
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        for attempt in range(self.max_retries + 1):
            try:
                response = await asyncio.wait_for(
                    self._make_request(messages, temp, tokens),
                    timeout=self.timeout
                )
                
                content = response.choices[0].message.content
                
                # Check for uncertainty indicators
                uncertainty_phrases = [
                    "i'm not sure",
                    "uncertain",
                    "cannot determine",
                    "insufficient information",
                    "need more data"
                ]
                
                # Retry with lower temperature if uncertain and retry enabled
                if retry_with_lower_temp and temp > 0 and attempt == 0:
                    if any(phrase in content.lower() for phrase in uncertainty_phrases):
                        logger.info("Retrying with temperature=0 due to uncertainty")
                        temp = 0
                        continue
                
                return {
                    "success": True,
                    "content": content,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    },
                    "model": response.model,
                    "error": None
                }
                
            except asyncio.TimeoutError:
                logger.warning(f"Timeout on attempt {attempt + 1}")
                if attempt == self.max_retries:
                    return {
                        "success": False,
                        "content": None,
                        "usage": None,
                        "error": f"Request timed out after {self.timeout}s"
                    }
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
                
            except Exception as e:
                logger.error(f"Error on attempt {attempt + 1}: {str(e)}")
                if attempt == self.max_retries:
                    return {
                        "success": False,
                        "content": None,
                        "usage": None,
                        "error": str(e)
                    }
                await asyncio.sleep(1 * (attempt + 1))
        
        return {
            "success": False,
            "content": None,
            "usage": None,
            "error": "Max retries exceeded"
        }
    
    async def _make_request(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ):
        """Make the actual API request with reasoning parameters if applicable."""
        # Base request parameters
        request_params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_completion_tokens": max_tokens,
            "top_p": 0.95,
        }
        
        # Add reasoning parameters for GPT-OSS and Qwen models
        if self.is_reasoning_model:
            request_params["reasoning_effort"] = self.reasoning_effort
            request_params["reasoning_format"] = self.reasoning_format
            logger.info(f"Using reasoning model with effort={self.reasoning_effort}")
        else:
            # Standard parameters for non-reasoning models
            request_params["max_tokens"] = max_tokens
            request_params["frequency_penalty"] = 0.1
            request_params["presence_penalty"] = 0.1
        
        return await self.async_client.chat.completions.create(**request_params)
    
    async def close(self):
        """Close the async client."""
        if self._async_client:
            await self._async_client.close()
            self._async_client = None


# Singleton instance
_groq_client: Optional[GroqClient] = None


def get_groq_client() -> GroqClient:
    """Get or create the Groq client singleton."""
    global _groq_client
    if _groq_client is None:
        _groq_client = GroqClient()
    return _groq_client
