"""LLM Factory for creating and managing language models."""

import time
from typing import Optional, Callable
from langchain_openai import ChatOpenAI
from openai import RateLimitError

from .settings import get_settings, Settings


class LLMFactory:
    """Factory for creating and managing LLM instances."""
    
    def __init__(self, settings: Optional[Settings] = None):
        """
        Initialize the LLM factory.
        
        Args:
            settings: Application settings (uses global if not provided)
        """
        self.settings = settings or get_settings()
        self._current_model_index = 0
    
    def create_llm(
        self, 
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> ChatOpenAI:
        """
        Create a new LLM instance.
        
        Args:
            model_name: Model to use (default from settings)
            temperature: Temperature setting (default from settings)
            
        Returns:
            Configured ChatOpenAI instance
        """
        self.settings.validate()
        
        model = model_name or self.settings.default_model
        temp = temperature if temperature is not None else self.settings.default_temperature
        
        return ChatOpenAI(
            model=model,
            temperature=temp,
            openai_api_key=self.settings.openrouter_api_key,
            openai_api_base=self.settings.openrouter_base_url,
            default_headers={
                "HTTP-Referer": "https://github.com/multi-agent-system",
                "X-Title": "Multi-Agent System",
            },
        )
    
    def get_fallback_model(self, current_model: str) -> Optional[str]:
        """
        Get the next fallback model in the list.
        
        Args:
            current_model: Current model that failed
            
        Returns:
            Next model name or None if no more fallbacks
        """
        models = self.settings.fallback_models
        try:
            current_idx = models.index(current_model)
            if current_idx < len(models) - 1:
                return models[current_idx + 1]
        except ValueError:
            # Current model not in list, return first fallback
            if models:
                return models[0]
        return None
    
    def invoke_with_retry(
        self,
        llm: ChatOpenAI,
        invoke_fn: Callable,
        *args,
        on_model_switch: Optional[Callable[[str], None]] = None,
        **kwargs
    ):
        """
        Invoke an LLM operation with retry and fallback logic.
        
        Args:
            llm: The LLM instance
            invoke_fn: Function to call (should accept llm as first arg)
            *args: Arguments for invoke_fn
            on_model_switch: Callback when switching models
            **kwargs: Keyword arguments for invoke_fn
            
        Returns:
            Result from invoke_fn
        """
        last_error = None
        current_llm = llm
        current_model = llm.model_name
        
        for attempt in range(self.settings.max_retries + 1):
            try:
                return invoke_fn(current_llm, *args, **kwargs)
            except RateLimitError as e:
                last_error = e
                if attempt < self.settings.max_retries:
                    wait_time = (attempt + 1) * self.settings.retry_delay_base
                    print(f"[!] Rate limited. Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    # Try fallback model
                    next_model = self.get_fallback_model(current_model)
                    if next_model:
                        print(f"[!] Switching to fallback model: {next_model}")
                        current_llm = self.create_llm(model_name=next_model)
                        current_model = next_model
                        if on_model_switch:
                            on_model_switch(next_model)
                        return invoke_fn(current_llm, *args, **kwargs)
                    else:
                        raise
        
        raise last_error


# Convenience function
def get_llm(model_name: Optional[str] = None, temperature: Optional[float] = None) -> ChatOpenAI:
    """Get an LLM instance using the default factory."""
    factory = LLMFactory()
    return factory.create_llm(model_name, temperature)
