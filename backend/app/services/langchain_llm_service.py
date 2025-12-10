"""
LangChain-based LLM Service
Unified interface for all LLM providers using LangChain framework
"""
from typing import Dict, Any, Optional, AsyncIterator, List
from enum import Enum
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

# LangChain imports
from langchain_core.language_models import BaseLanguageModel
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableParallel

# LangChain provider imports
from langchain_openai import ChatOpenAI

# Optional import for Anthropic - may not be installed
try:
    from langchain_anthropic import ChatAnthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ChatAnthropic = None
    ANTHROPIC_AVAILABLE = False
    logging.warning("langchain_anthropic not installed. Anthropic provider will be unavailable.")

# Custom exception
class LangChainLLMException(Exception):
    """Exception raised for LangChain LLM errors"""
    pass

class ProviderType(str, Enum):
    """Supported LLM provider types"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OPENAI_COMPATIBLE = "openai_compatible"

logger = logging.getLogger(__name__)

class LangChainLLMService:
    """
    LangChain-based LLM service providing unified interface for multiple providers
    
    This service replaces the original LLM service with LangChain framework,
    providing better abstraction, tool calling support, and chain orchestration.
    """
    
    def __init__(self, config: dict[str, Any]):
        """
        Initialize LangChain LLM service with provider configurations
        
        Args:
            config: Dictionary of provider configurations
                {
                    "provider_name": {
                        "api_key": "...",
                        "base_url": "https://...",
                        "model": "...",
                        "api_type": "openai" | "anthropic" | "openai_compatible",
                        "enabled": True/False,
                        "temperature": 0.7,
                        "max_tokens": 2000
                    }
                }
        """
        self.providers: Dict[str, Dict[str, Any]] = {}
        self.models: Dict[str, BaseLanguageModel] = {}
        self.chains: Dict[str, Any] = {}
        self.default_provider: Optional[str] = None
        
        self._init_providers(config)
        logger.info(f"Initialized LangChain LLM service with {len(self.models)} providers")

    def get_model(self, provider_name: Optional[str] = None) -> Optional[BaseLanguageModel]:
        """
        Get model instance for provider
        
        Args:
            provider_name: Optional provider name. If None, returns default or first available.
            
        Returns:
            LangChain model instance or None
        """
        name = provider_name or self.default_provider
        
        # If no specific provider and no default, try first available
        if not name and self.models:
            name = next(iter(self.models))
            
        if not name or name not in self.models:
            return None
            
        return self.models[name]

    async def set_default_provider(self, provider_name: str) -> None:
        """
        Set default LLM provider
        
        Args:
            provider_name: Name of the provider to set as default
            
        Raises:
            LangChainLLMException: If provider is not configured
        """
        if provider_name not in self.models:
            raise LangChainLLMException(f"Provider not configured: {provider_name}")
            
        self.default_provider = provider_name
        logger.info(f"Default LLM provider set to: {provider_name}")
    
    def _init_providers(self, config: Dict[str, Any]):
        """Initialize all enabled LLM providers using LangChain"""
        for name, provider_config in config.items():
            if provider_config.get("enabled", True):
                try:
                    model = self._create_langchain_model(name, provider_config)
                    self.providers[name] = provider_config
                    self.models[name] = model
                    logger.info(f"Successfully initialized LangChain provider: {name}")
                except Exception as e:
                    logger.error(f"Failed to initialize provider {name}: {e}")
    
    def _create_langchain_model(self, name: str, config: Dict[str, Any]) -> BaseLanguageModel:
        """
        Create LangChain model instance based on provider type
        
        Args:
            name: Provider name
            config: Provider configuration
            
        Returns:
            LangChain model instance
        """
        api_type = config.get("api_type", "openai")
        api_key = config.get("api_key", "")
        
        if not api_key:
            raise ValueError(f"API key is required for provider {name}")
        
        # Check if API key is still encrypted
        if api_key.startswith("gAAAAA"):
            raise ValueError(f"API key for provider {name} is still encrypted")
        
        common_params = {
            "temperature": config.get("temperature", 0.7),
            "max_tokens": config.get("max_tokens", 2000),
            "timeout": config.get("timeout", 60),
        }
        
        if api_type == ProviderType.OPENAI:
            return ChatOpenAI(
                api_key=api_key,
                base_url=config.get("base_url", "https://api.openai.com/v1"),
                model=config["model"],
                **common_params
            )
        
        elif api_type == ProviderType.ANTHROPIC:
            if not ANTHROPIC_AVAILABLE or ChatAnthropic is None:
                raise LangChainLLMException(
                    "Anthropic provider not available. Please install langchain-anthropic package."
                )
            return ChatAnthropic(
                api_key=api_key,
                base_url=config.get("base_url", "https://api.anthropic.com"),
                model=config["model"],
                **common_params
            )
        

        
        elif api_type == ProviderType.OPENAI_COMPATIBLE:
            # For custom providers that use OpenAI-compatible API
            return ChatOpenAI(
                api_key=api_key or "dummy-key",  # Some custom APIs don't need keys
                base_url=config["base_url"],
                model=config["model"],
                **common_params
            )
        
        else:
            raise ValueError(f"Unsupported API type: {api_type}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True
    )
    async def generate(
        self,
        prompt: str,
        provider_name: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate text using specified LLM provider via LangChain
        
        Args:
            prompt: User prompt
            provider_name: Name of the provider to use
            system_prompt: Optional system prompt
            temperature: Optional override for sampling temperature
            max_tokens: Optional override for max tokens
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Generated text
            
        Raises:
            LangChainLLMException: If generation fails
        """
        if provider_name not in self.models:
            raise LangChainLLMException(f"Provider not configured: {provider_name}")
        
        model = self.models[provider_name]
        
        try:
            # Build message chain
            if system_prompt:
                messages = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=prompt)
                ]
            else:
                messages = [HumanMessage(content=prompt)]
            
            # Override parameters if provided
            if temperature is not None or max_tokens is not None:
                # Create a new model instance with overridden parameters
                model = self._create_model_with_overrides(
                    provider_name, temperature, max_tokens
                )
            
            # Generate response
            response = await model.ainvoke(messages)
            
            # Handle different response types
            if hasattr(response, 'content'):
                return response.content
            elif isinstance(response, str):
                return response
            else:
                return str(response)
                
        except Exception as e:
            logger.error(f"LangChain generation failed for provider '{provider_name}': {e}")
            raise LangChainLLMException(f"LLM generation failed: {str(e)}")
    
    async def generate_structured(
        self,
        prompt: str,
        provider_name: str,
        output_schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate structured output using LangChain's JSON parsing
        
        Args:
            prompt: User prompt
            provider_name: Name of the provider to use
            output_schema: Expected JSON output schema
            system_prompt: Optional system prompt
            temperature: Optional temperature override
            **kwargs: Additional parameters
            
        Returns:
            Parsed structured output as dictionary
        """
        if provider_name not in self.models:
            raise LangChainLLMException(f"Provider not configured: {provider_name}")
        
        try:
            model = self.models[provider_name]
            
            # Create chain with JSON output parser
            parser = JsonOutputParser()
            
            # Build prompt with format instructions
            format_instructions = parser.get_format_instructions()
            
            if system_prompt:
                full_prompt = ChatPromptTemplate.from_messages([
                    ("system", "{system_prompt}\n\n{format_instructions}"),
                    ("human", "{prompt}")
                ])
            else:
                full_prompt = ChatPromptTemplate.from_messages([
                    ("system", "{format_instructions}"),
                    ("human", "{prompt}")
                ])
            
            # Create chain
            chain = full_prompt | model | parser
            
            # Invoke chain
            result = await chain.ainvoke({
                "system_prompt": system_prompt or "",
                "prompt": prompt,
                "format_instructions": format_instructions
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Structured generation failed for provider '{provider_name}': {e}")
            raise LangChainLLMException(f"Structured generation failed: {str(e)}")
    
    async def stream_generate(
        self,
        prompt: str,
        provider_name: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """
        Generate text with streaming response using LangChain
        
        Args:
            prompt: User prompt
            provider_name: Name of the provider to use
            system_prompt: Optional system prompt
            temperature: Optional temperature override
            max_tokens: Optional max tokens override
            **kwargs: Additional parameters
            
        Yields:
            Text chunks as they are generated
        """
        if provider_name not in self.models:
            raise LangChainLLMException(f"Provider not configured: {provider_name}")
        
        model = self.models[provider_name]
        
        try:
            # Build messages
            if system_prompt:
                messages = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=prompt)
                ]
            else:
                messages = [HumanMessage(content=prompt)]
            
            # Override parameters if provided
            if temperature is not None or max_tokens is not None:
                model = self._create_model_with_overrides(
                    provider_name, temperature, max_tokens
                )
            
            # Stream response
            async for chunk in model.astream(messages):
                if hasattr(chunk, 'content') and chunk.content:
                    yield chunk.content
                elif isinstance(chunk, str):
                    yield chunk
                    
        except Exception as e:
            logger.error(f"LangChain streaming failed for provider '{provider_name}': {e}")
            raise LangChainLLMException(f"LLM streaming failed: {str(e)}")
    
    def _create_model_with_overrides(
        self,
        provider_name: str,
        temperature: Optional[float],
        max_tokens: Optional[int]
    ) -> BaseLanguageModel:
        """Create a new model instance with parameter overrides"""
        config = self.providers[provider_name].copy()
        
        if temperature is not None:
            config["temperature"] = temperature
        if max_tokens is not None:
            config["max_tokens"] = max_tokens
        
        return self._create_langchain_model(provider_name, config)
    
    def create_analysis_chain(
        self,
        provider_name: str,
        system_prompt_template: str,
        output_parser: Optional[Any] = None
    ) -> Any:
        """
        Create a reusable analysis chain for specific provider
        
        Args:
            provider_name: Name of the provider
            system_prompt_template: System prompt template with {format_instructions} placeholder
            output_parser: Optional output parser (e.g., JsonOutputParser)
            
        Returns:
            Configured LangChain chain
        """
        if provider_name not in self.models:
            raise LangChainLLMException(f"Provider not configured: {provider_name}")
        
        model = self.models[provider_name]
        
        # Build prompt template
        if output_parser:
            format_instructions = output_parser.get_format_instructions()
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt_template.format(format_instructions=format_instructions)),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="context", optional=True)
            ])
            chain = prompt | model | output_parser
        else:
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt_template),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="context", optional=True)
            ])
            chain = prompt | model | StrOutputParser()
        
        # Cache the chain for reuse
        chain_key = f"{provider_name}_analysis"
        self.chains[chain_key] = chain
        
        return chain
    
    async def run_chain(
        self,
        chain_key: str,
        inputs: Dict[str, Any]
    ) -> Any:
        """
        Run a cached chain with inputs
        
        Args:
            chain_key: Key of the cached chain
            inputs: Input dictionary for the chain
            
        Returns:
            Chain output
        """
        if chain_key not in self.chains:
            raise LangChainLLMException(f"Chain not found: {chain_key}")
        
        chain = self.chains[chain_key]
        
        try:
            result = await chain.ainvoke(inputs)
            return result
        except Exception as e:
            logger.error(f"Chain execution failed for '{chain_key}': {e}")
            raise LangChainLLMException(f"Chain execution failed: {str(e)}")
    
    async def list_providers(self) -> List[Dict[str, Any]]:
        """List all configured providers in the format expected by the API"""
        providers = []
        for name, provider in self.providers.items():
            # Check if provider has API key configured
            has_api_key = "api_key" in provider and bool(provider["api_key"])
            
            # Create masked API key for display
            api_key_masked = ""
            if has_api_key:
                api_key = provider["api_key"]
                if len(api_key) > 4:
                    api_key_masked = "*" * (len(api_key) - 4) + api_key[-4:]
                else:
                    api_key_masked = "*" * len(api_key)
            
            provider_info = {
                "provider_name": name,
                "base_url": provider.get("base_url", ""),
                "model": provider["model"],
                "api_type": provider["api_type"],
                "enabled": provider.get("enabled", True),
                "has_api_key": has_api_key,
                "api_key_masked": api_key_masked
            }
            providers.append(provider_info)
        
        return providers
    
    def is_provider_available(self, provider_name: str) -> bool:
        """Check if a provider is configured and available"""
        return provider_name in self.models
    
    def get_provider_info(self, provider_name: str) -> Optional[Dict[str, str]]:
        """Get information about a specific provider"""
        if provider_name not in self.providers:
            return None
        
        provider = self.providers[provider_name]
        return {
            "name": provider_name,
            "model": provider["model"],
            "type": provider["api_type"],
            "enabled": provider.get("enabled", True)
        }
    
    def get_model(self, provider_name: str) -> Optional[BaseLanguageModel]:
        """Get the LangChain model instance for a provider"""
        return self.models.get(provider_name)
    
    def get_default_provider(self) -> Optional[str]:
        """Get the default LLM provider name"""
        # Get default provider from the config service
        # This method would typically get the default from the integration service's config
        # For now, return the first available provider as fallback
        if self.providers:
            # Look for a provider marked as default in the config
            for name, provider in self.providers.items():
                if provider.get("is_default", False):
                    return name
            # If no explicit default, return first provider
            return next(iter(self.providers.keys()))
        return None
    
    async def test_provider(self, provider_name: str) -> Dict[str, Any]:
        """
        Test if a provider is working correctly
        
        Args:
            provider_name: Name of the provider to test
            
        Returns:
            Test result with status and details
        """
        if provider_name not in self.models:
            return {
                "status": "error",
                "message": f"Provider not configured: {provider_name}"
            }
        
        try:
            # Simple test message
            test_message = "Hello! Please respond with 'OK' to confirm you're working."
            response = await self.generate(
                prompt=test_message,
                provider_name=provider_name,
                max_tokens=10
            )
            
            if "OK" in response or "ok" in response.lower():
                return {
                    "status": "success",
                    "message": "Provider is working correctly",
                    "response": response.strip()
                }
            else:
                return {
                    "status": "warning",
                    "message": "Provider responded but with unexpected output",
                    "response": response.strip()
                }
                
        except Exception as e:
            return {
                "status": "error",
                "message": f"Provider test failed: {str(e)}"
            }

    async def add_provider(
        self,
        provider_name: str,
        api_key: str,
        api_base: str,
        api_type: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        timeout: int = 60,
        enabled: bool = True
    ) -> Dict[str, Any]:
        """
        Add a new LLM provider dynamically
        
        Args:
            provider_name: Name for the new provider
            api_key: API key for the provider
            api_base: Base URL for the API
            api_type: API type ('openai', 'anthropic', 'openai_compatible')
            model: Model name to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            timeout: Request timeout in seconds
            enabled: Whether the provider is enabled
            
        Returns:
            Success result with provider info
        """
        try:
            if provider_name in self.providers:
                return {
                    "status": "error",
                    "message": f"Provider '{provider_name}' already exists"
                }
            
            # Create provider configuration
            provider_config = {
                "api_key": api_key,
                "base_url": api_base,
                "api_type": api_type,
                "model": model,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "timeout": timeout,
                "enabled": enabled
            }
            
            # Create LangChain model
            model = self._create_langchain_model(provider_name, provider_config)
            
            # Add to services
            self.providers[provider_name] = provider_config
            self.models[provider_name] = model
            
            logger.info(f"Successfully added provider: {provider_name}")
            
            return {
                "status": "success",
                "message": f"Provider '{provider_name}' added successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to add provider '{provider_name}': {e}")
            return {
                "status": "error",
                "message": f"Failed to add provider: {str(e)}"
            }
    
    async def update_provider(
        self,
        provider_name: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Update an existing LLM provider configuration
        
        Args:
            provider_name: Name of the provider to update
            **kwargs: Updated configuration parameters
            
        Returns:
            Success result with updated provider info
        """
        try:
            if provider_name not in self.providers:
                return {
                    "status": "error",
                    "message": f"Provider '{provider_name}' not found"
                }
            
            # Update provider configuration
            current_config = self.providers[provider_name].copy()
            current_config.update(kwargs)
            
            # Remove old model if it exists
            if provider_name in self.models:
                del self.models[provider_name]
            
            # Create updated LangChain model
            updated_model = self._create_langchain_model(provider_name, current_config)
            
            # Update provider configuration and model
            self.providers[provider_name] = current_config
            self.models[provider_name] = updated_model
            
            logger.info(f"Successfully updated provider: {provider_name}")
            
            return {
                "status": "success",
                "message": f"Provider '{provider_name}' updated successfully",
                "provider": current_config
            }
            
        except Exception as e:
            logger.error(f"Failed to update provider '{provider_name}': {e}")
            return {
                "status": "error",
                "message": f"Failed to update provider: {str(e)}"
            }

    async def remove_provider(self, provider_name: str) -> Dict[str, Any]:
        """
        Remove an existing LLM provider
        
        Args:
            provider_name: Name of the provider to remove
            
        Returns:
            Success result
        """
        try:
            if provider_name not in self.providers:
                return {
                    "status": "error",
                    "message": f"Provider '{provider_name}' not found"
                }
            
            # Remove from services
            del self.providers[provider_name]
            if provider_name in self.models:
                del self.models[provider_name]
            
            # Clean up any chains that use this provider
            chains_to_remove = [key for key in self.chains.keys() if provider_name in key]
            for chain_key in chains_to_remove:
                del self.chains[chain_key]
            
            logger.info(f"Successfully removed provider: {provider_name}")
            
            return {
                "status": "success",
                "message": f"Provider '{provider_name}' removed successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to remove provider '{provider_name}': {e}")
            return {
                "status": "error",
                "message": f"Failed to remove provider: {str(e)}"
            }

# Global service instance
_langchain_llm_service: Optional[LangChainLLMService] = None

def get_langchain_llm_service(config: Optional[Dict[str, Any]] = None) -> Optional[LangChainLLMService]:
    """
    Get or create global LangChain LLM service instance
    
    Args:
        config: Optional provider configurations. If provided, will reinitialize the service.
    
    Returns:
        LangChainLLMService instance
    """
    global _langchain_llm_service
    
    # Check for stale instance (missing new methods)
    if _langchain_llm_service is not None and config is None:
        if not hasattr(_langchain_llm_service, 'set_default_provider'):
            logger.warning("Detected stale LangChainLLMService instance. Re-initializing with existing config.")
            try:
                # Attempt to recreate with existing config
                old_config = _langchain_llm_service.providers
                _langchain_llm_service = LangChainLLMService(old_config)
            except Exception as e:
                logger.error(f"Failed to re-initialize stale LangChainLLMService: {e}")
                # Fallback: force None so it might be re-initialized later if config is provided
                _langchain_llm_service = None

    if config is not None:
        _langchain_llm_service = LangChainLLMService(config)
    elif _langchain_llm_service is None:
        logger.warning("LangChain LLM service not initialized. Provide configuration first.")
    
    return _langchain_llm_service