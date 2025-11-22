"""
LLM Service for managing multiple LLM providers (OpenAI and Anthropic)
"""
from typing import Dict, Any, Optional, AsyncIterator, List
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
import asyncio
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)


class LLMAPIException(Exception):
    """Exception raised for LLM API errors"""
    pass


class LLMService:
    """Service for managing and calling multiple LLM providers"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize LLM service with provider configurations
        
        Args:
            config: Dictionary of provider configurations
                {
                    "provider_name": {
                        "api_key": "...",
                        "base_url": "https://...",
                        "model": "...",
                        "api_type": "openai" | "anthropic",
                        "enabled": True/False
                    }
                }
        """
        self.providers: Dict[str, Dict[str, Any]] = {}
        self._init_providers(config)
    
    def _init_providers(self, config: Dict[str, Any]):
        """Initialize all enabled LLM providers"""
        import logging
        logger = logging.getLogger(__name__)
        
        for name, provider_config in config.items():
            if provider_config.get("enabled", True):
                try:
                    self.providers[name] = self._init_provider(name, provider_config)
                    logger.info(f"Successfully initialized LLM provider: {name}")
                except Exception as e:
                    logger.error(f"Failed to initialize provider {name}: {e}")
                    # Don't add to providers if initialization fails
    
    def _init_provider(self, name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initialize a single LLM provider client
        
        Args:
            name: Provider name
            config: Provider configuration
            
        Returns:
            Dictionary with client, model, and type information
        """
        api_type = config.get("api_type", "openai")
        api_key = config.get("api_key", "")
        
        if not api_key:
            raise ValueError(f"API key is required for provider {name}")
        
        # Check if API key is still encrypted (should not happen)
        if api_key.startswith("gAAAAA"):
            raise ValueError(f"API key for provider {name} is still encrypted. Please reconfigure the provider.")
        
        if api_type == "openai":
            # Support OpenAI official and compatible APIs
            client = AsyncOpenAI(
                api_key=api_key,
                base_url=config.get("base_url", "https://api.openai.com/v1")
            )
            return {
                "client": client,
                "model": config["model"],
                "type": "openai"
            }
        elif api_type == "anthropic":
            # Support Anthropic official and compatible APIs
            client = AsyncAnthropic(
                api_key=api_key,
                base_url=config.get("base_url", "https://api.anthropic.com")
            )
            return {
                "client": client,
                "model": config["model"],
                "type": "anthropic"
            }
        else:
            raise ValueError(f"Unsupported API type: {api_type}")
    
    async def generate(
        self,
        prompt: str,
        provider_name: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text using specified LLM provider
        
        Args:
            prompt: User prompt
            provider_name: Name of the provider to use
            system_prompt: Optional system prompt
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
            
        Raises:
            LLMAPIException: If API call fails
        """
        if provider_name not in self.providers:
            raise LLMAPIException(f"Provider not configured: {provider_name}")
        
        provider = self.providers[provider_name]
        
        try:
            if provider["type"] == "openai":
                return await self._generate_openai(
                    provider["client"],
                    provider["model"],
                    prompt,
                    system_prompt,
                    temperature,
                    max_tokens
                )
            elif provider["type"] == "anthropic":
                return await self._generate_anthropic(
                    provider["client"],
                    provider["model"],
                    prompt,
                    system_prompt,
                    temperature,
                    max_tokens
                )
        except Exception as e:
            raise LLMAPIException(f"LLM API call failed: {str(e)}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((Exception,)),
        reraise=True
    )
    async def _generate_openai(
        self,
        client: AsyncOpenAI,
        model: str,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int]
    ) -> str:
        """
        Generate text using OpenAI-compatible API
        
        Includes retry logic for transient failures
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        kwargs = {
            "model": model,
            "messages": messages,
            "temperature": temperature
        }
        
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        
        response = await client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    
    async def stream_generate(
        self,
        prompt: str,
        provider_name: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> AsyncIterator[str]:
        """
        Generate text with streaming response
        
        Args:
            prompt: User prompt
            provider_name: Name of the provider to use
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Yields:
            Text chunks as they are generated
            
        Raises:
            LLMAPIException: If API call fails
        """
        if provider_name not in self.providers:
            raise LLMAPIException(f"Provider not configured: {provider_name}")
        
        provider = self.providers[provider_name]
        
        try:
            if provider["type"] == "openai":
                async for chunk in self._stream_openai(
                    provider["client"],
                    provider["model"],
                    prompt,
                    system_prompt,
                    temperature,
                    max_tokens
                ):
                    yield chunk
            elif provider["type"] == "anthropic":
                async for chunk in self._stream_anthropic(
                    provider["client"],
                    provider["model"],
                    prompt,
                    system_prompt,
                    temperature,
                    max_tokens
                ):
                    yield chunk
        except Exception as e:
            raise LLMAPIException(f"LLM streaming failed: {str(e)}")
    
    async def _stream_openai(
        self,
        client: AsyncOpenAI,
        model: str,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int]
    ) -> AsyncIterator[str]:
        """Stream text generation using OpenAI-compatible API"""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        kwargs = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "stream": True
        }
        
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        
        stream = await client.chat.completions.create(**kwargs)
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((Exception,)),
        reraise=True
    )
    async def _generate_anthropic(
        self,
        client: AsyncAnthropic,
        model: str,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int]
    ) -> str:
        """
        Generate text using Anthropic-compatible API
        
        Includes retry logic for transient failures
        """
        kwargs = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens or 4096,
            "temperature": temperature
        }
        
        if system_prompt:
            kwargs["system"] = system_prompt
        
        response = await client.messages.create(**kwargs)
        return response.content[0].text
    
    async def _stream_anthropic(
        self,
        client: AsyncAnthropic,
        model: str,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: Optional[int]
    ) -> AsyncIterator[str]:
        """Stream text generation using Anthropic-compatible API"""
        kwargs = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens or 4096,
            "temperature": temperature,
            "stream": True
        }
        
        if system_prompt:
            kwargs["system"] = system_prompt
        
        async with client.messages.stream(**kwargs) as stream:
            async for text in stream.text_stream:
                yield text
    
    def list_providers(self) -> List[Dict[str, str]]:
        """
        List all configured providers
        
        Returns:
            List of provider information dictionaries
        """
        return [
            {
                "name": name,
                "model": provider["model"],
                "type": provider["type"]
            }
            for name, provider in self.providers.items()
        ]
    
    def is_provider_available(self, provider_name: str) -> bool:
        """Check if a provider is configured and available"""
        return provider_name in self.providers
    
    def get_provider_info(self, provider_name: str) -> Optional[Dict[str, str]]:
        """Get information about a specific provider"""
        if provider_name not in self.providers:
            return None
        
        provider = self.providers[provider_name]
        return {
            "name": provider_name,
            "model": provider["model"],
            "type": provider["type"]
        }
