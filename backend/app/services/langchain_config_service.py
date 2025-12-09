"""
LangChain-based Configuration Service
Enhanced configuration management for LangChain integration
"""
from typing import Dict, Any, Optional, List
import json
import logging
from pathlib import Path
import os

# LangChain imports
from langchain_core.callbacks import BaseCallbackHandler

# Core encryption
from ..core.encryption import encrypt_value, decrypt_value

logger = logging.getLogger(__name__)

class LangChainConfigService:
    """
    Enhanced configuration service for LangChain framework
    
    Features:
    - Encrypted configuration storage (field-level)
    - LangChain-specific settings
    - Provider management with automatic validation
    - Dynamic configuration updates
    - LangChain callback handlers configuration
    """
    
    def __init__(self, config_file_path: str = None):
        """
        Initialize LangChain configuration service
        
        Args:
            config_file_path: Path to configuration file
        """
        if config_file_path is None:
            # Calculate backend root from this file: backend/app/services/langchain_config_service.py
            BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
            config_file_path = str(BACKEND_ROOT / "data" / "config.json")
            
        self.config_file_path = Path(config_file_path)
        self.config_file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Load existing configuration
        self.config = self._load_config()
        
        logger.info(f"Initialized LangChain config service: {config_file_path}")
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        if not self.config_file_path.exists():
            return self._get_default_config()
        
        try:
            # Read raw content first
            with open(self.config_file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            config = None
            loaded_content = None
            
            # Try parsing as JSON first
            try:
                loaded_content = json.loads(content)
                if isinstance(loaded_content, dict):
                    config = loaded_content
                elif isinstance(loaded_content, str):
                    # It's a JSON string, possibly the encrypted blob
                    content = loaded_content
            except json.JSONDecodeError:
                # Not valid JSON, assume it's the raw encrypted blob
                pass
            
            # If config is not set yet, it means we have an encrypted blob (in 'content')
            if config is None:
                config = self._decrypt_legacy_config(content)
            
            if config is None:
                # If we still don't have a config, something is wrong
                logger.error("Failed to parse or decrypt config file")
                # Try to backup the corrupted/unreadable file
                try:
                    backup_path = self.config_file_path.with_suffix('.json.bak')
                    self.config_file_path.rename(backup_path)
                    logger.info(f"Backed up unreadable config to {backup_path}")
                except Exception as e:
                    logger.error(f"Failed to backup config: {e}")
                
                return self._get_default_config()

            # Validate and migrate configuration
            migrated_config = self._validate_and_migrate_config(config)
            
            # If we migrated from legacy format (i.e. we had to decrypt the whole file),
            # or if the file content was just a string, save the new format immediately
            if config != migrated_config or isinstance(loaded_content, str) or (loaded_content is None):
                 self.save_config(migrated_config)
                 
            return migrated_config
            
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            logger.info("Using default configuration")
            return self._get_default_config()

    def _decrypt_legacy_config(self, encrypted_content: str) -> Optional[Dict[str, Any]]:
        """Attempt to decrypt legacy configuration using .config_key or machine key"""
        from cryptography.fernet import Fernet
        
        # 1. Try .config_key if it exists (Legacy method)
        config_key_path = self.config_file_path.parent / ".config_key"
        if config_key_path.exists():
            try:
                with open(config_key_path, 'r', encoding='utf-8') as f:
                    key = f.read().strip()
                f = Fernet(key.encode())
                decrypted = f.decrypt(encrypted_content.encode()).decode()
                return json.loads(decrypted)
            except Exception as e:
                logger.warning(f"Failed to decrypt using .config_key: {e}")
        
        # 2. Try machine-derived key (New method fallback)
        try:
            from ..core.encryption import get_fernet
            f = get_fernet()
            decrypted = f.decrypt(encrypted_content.encode()).decode()
            return json.loads(decrypted)
        except Exception as e:
            logger.warning(f"Failed to decrypt using machine key: {e}")
            
        return None

    def save_config(self, config: Optional[Dict[str, Any]] = None):
        """Public method to save config (alias for _save_config but accepts config arg)"""
        if config:
            self.config = config
        self._save_config()

    def _validate_and_migrate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate configuration and migrate from old format if needed"""
        default_config = self._get_default_config()
        migrated_config = default_config.copy()
        
        # Migrate existing LLM providers
        if "llm_providers" in config:
            for name, provider_config in config["llm_providers"].items():
                if isinstance(provider_config, dict):
                    # Decrypt API key if needed
                    api_key = provider_config.get("api_key", "")
                    if api_key and api_key.startswith("gAAAAA"):
                        api_key = decrypt_value(api_key)
                    
                    # Ensure provider has required fields for LangChain
                    migrated_provider = {
                        "api_key": api_key,
                        "base_url": provider_config.get("base_url", ""),
                        "model": provider_config.get("model", ""),
                        "api_type": provider_config.get("api_type", "openai"),
                        "enabled": provider_config.get("enabled", True),
                        "temperature": provider_config.get("temperature", 0.7),
                        "max_tokens": provider_config.get("max_tokens", 2000),
                        "timeout": provider_config.get("timeout", 60)
                    }
                    migrated_config["llm_providers"][name] = migrated_provider
        
        # Migrate search providers
        if "search_providers" in config:
            for name, provider_config in config["search_providers"].items():
                if isinstance(provider_config, dict):
                    # Decrypt API key if needed
                    api_key = provider_config.get("api_key", "")
                    if api_key and api_key.startswith("gAAAAA"):
                        api_key = decrypt_value(api_key)
                    
                    migrated_provider = provider_config.copy()
                    migrated_provider["api_key"] = api_key
                    migrated_config["search_providers"][name] = migrated_provider
                else:
                    migrated_config["search_providers"][name] = provider_config
        
        # Migrate MCP servers
        if "mcp_servers" in config:
            migrated_config["mcp_servers"].update(config["mcp_servers"])
        
        # Add LangChain-specific settings
        if "langchain_settings" in config:
            migrated_config["langchain_settings"].update(config["langchain_settings"])
        
        return migrated_config
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration structure"""
        return {
            "llm_providers": {},
            "search_providers": {
                "serpapi": {"enabled": False, "api_key": ""},
                "tavily": {"enabled": False, "api_key": ""},
                "duckduckgo": {"enabled": True},
                "wikipedia": {"enabled": True},
                "pubmed": {"enabled": False}
            },
            "mcp_servers": {},
            "langchain_settings": {
                "enable_agents": True,
                "enable_structured_outputs": True,
                "enable_retrieval_qa": True,
                "enable_memory": False,
                "default_temperature": 0.7,
                "default_max_tokens": 2000,
                "max_iterations": 3,
                "handle_parsing_errors": True,
                "verbose_logging": False
            },
            "default_providers": {
                "llm": "",
                "search": "auto"
            }
        }
    
    def _ensure_serializable(self, obj):
        """Ensure an object is JSON serializable by converting Pydantic models and other non-serializable types"""
        if isinstance(obj, dict):
            return {k: self._ensure_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._ensure_serializable(item) for item in obj]
        elif hasattr(obj, 'dict'):  # Pydantic model
            return self._ensure_serializable(obj.dict())
        elif hasattr(obj, 'model_dump'):  # Newer Pydantic versions
            return self._ensure_serializable(obj.model_dump())
        else:
            return obj
    
    def _save_config(self):
        """Save configuration to file"""
        try:
            # Create a copy for saving (encrypt sensitive values)
            config_to_save = self.config.copy()
            
            # Encrypt LLM provider API keys
            if "llm_providers" in config_to_save:
                # Need deep copy to avoid modifying in-memory config
                config_to_save["llm_providers"] = json.loads(json.dumps(config_to_save["llm_providers"]))
                for provider in config_to_save["llm_providers"].values():
                    if "api_key" in provider and provider["api_key"]:
                        provider["api_key"] = encrypt_value(provider["api_key"])
            
            # Encrypt search provider API keys
            if "search_providers" in config_to_save:
                config_to_save["search_providers"] = json.loads(json.dumps(config_to_save["search_providers"]))
                for provider in config_to_save["search_providers"].values():
                    if "api_key" in provider and provider["api_key"]:
                        provider["api_key"] = encrypt_value(provider["api_key"])
            
            with open(self.config_file_path, 'w', encoding='utf-8') as f:
                json.dump(config_to_save, f, indent=2, ensure_ascii=False)
                
            logger.info("Configuration saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            raise
    
    def add_langchain_llm_provider(
        self,
        provider_name: str,
        api_key: str,
        base_url: str = "",
        model: str = "",
        api_type: str = "openai",
        enabled: bool = True,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        timeout: int = 60
    ):
        """Add or update LangChain LLM provider"""
        if not provider_name:
            raise ValueError("Provider name cannot be empty")
        
        if not model:
            raise ValueError("Model name cannot be empty")
        
        if api_type not in ["openai", "anthropic", "ollama", "openai_compatible"]:
            raise ValueError(f"Unsupported API type: {api_type}")
        
        self.config["llm_providers"][provider_name] = {
            "api_key": api_key,
            "base_url": base_url,
            "model": model,
            "api_type": api_type,
            "enabled": enabled,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "timeout": timeout
        }
        
        self._save_config()
        logger.info(f"Added LangChain LLM provider: {provider_name}")
    
    def get_langchain_llm_providers(self) -> Dict[str, Dict[str, Any]]:
        """Get all LangChain LLM providers (with masked API keys)"""
        providers = {}
        for name, config in self.config["llm_providers"].items():
            provider_copy = config.copy()
            provider_copy["api_key"] = self.mask_api_key(config.get("api_key", ""))
            providers[name] = provider_copy
        return providers
    
    def get_langchain_llm_provider(self, provider_name: str) -> Optional[Dict[str, Any]]:
        """Get specific LangChain LLM provider (with masked API key)"""
        provider = self.config["llm_providers"].get(provider_name)
        if provider:
            provider_copy = provider.copy()
            provider_copy["api_key"] = self.mask_api_key(provider.get("api_key", ""))
            return provider_copy
        return None
    
    def get_unmasked_llm_provider(self, provider_name: str) -> Optional[Dict[str, Any]]:
        """Get LLM provider with unmasked API key (for internal use)"""
        return self.config["llm_providers"].get(provider_name)
    
    def update_langchain_search_provider(
        self,
        provider_name: str,
        enabled: bool,
        api_key: str = ""
    ):
        """Update LangChain search provider configuration"""
        if provider_name in ["serpapi", "tavily"]:
            self.config["search_providers"][provider_name] = {
                "enabled": enabled,
                "api_key": api_key
            }
        elif provider_name in ["duckduckgo", "wikipedia", "pubmed"]:
            self.config["search_providers"][provider_name] = {
                "enabled": enabled
            }
        
        self._save_config()
        logger.info(f"Updated search provider: {provider_name}")
    
    def get_langchain_search_providers(self) -> Dict[str, Dict[str, Any]]:
        """Get all search providers configuration"""
        providers = {}
        for name, config in self.config["search_providers"].items():
            provider_copy = config.copy()
            if "api_key" in provider_copy:
                provider_copy["api_key"] = self.mask_api_key(config.get("api_key", ""))
            providers[name] = provider_copy
        return providers
    
    def add_mcp_server(
        self,
        server_name: str,
        command: str,
        args: List[str],
        env: Optional[Dict[str, str]] = None,
        values: Optional[Dict[str, Any]] = None,
        enabled: bool = True
    ):
        """Add or update MCP server configuration"""
        # Ensure all values are JSON serializable dictionaries
        self.config["mcp_servers"][server_name] = {
            "command": str(command),
            "args": list(args) if args else [],
            "env": dict(env) if env else {},
            "values": dict(values) if values else {},
            "enabled": bool(enabled)
        }
        
        self._save_config()
        logger.info(f"Added MCP server: {server_name}")
    
    def get_mcp_servers(self) -> Dict[str, Dict[str, Any]]:
        """Get all MCP server configurations"""
        return self.config["mcp_servers"].copy()
    
    def update_mcp_servers(self, mcp_servers: Dict[str, Dict[str, Any]]):
        """Update MCP server configurations"""
        for server_name, server_config in mcp_servers.items():
            # Ensure server config is JSON serializable
            serializable_config = self._ensure_serializable(server_config)
            self.config["mcp_servers"][server_name] = serializable_config
        self._save_config()
        logger.info(f"Updated MCP servers: {list(mcp_servers.keys())}")
    
    def delete_mcp_server(self, server_name: str):
        """Delete a specific MCP server configuration"""
        if server_name in self.config["mcp_servers"]:
            del self.config["mcp_servers"][server_name]
            self._save_config()
            logger.info(f"Deleted MCP server: {server_name}")
        else:
            raise ValueError(f"MCP server '{server_name}' not found")
    
    def update_langchain_settings(self, settings: Dict[str, Any]):
        """Update LangChain-specific settings"""
        self.config["langchain_settings"].update(settings)
        self._save_config()
        logger.info("Updated LangChain settings")
    
    def get_langchain_settings(self) -> Dict[str, Any]:
        """Get LangChain settings"""
        return self.config["langchain_settings"].copy()
    
    def set_default_provider(self, provider_type: str, provider_name: str):
        """Set default provider for specific type"""
        if provider_type not in ["llm", "search"]:
            raise ValueError(f"Invalid provider type: {provider_type}")
        
        self.config["default_providers"][provider_type] = provider_name
        self._save_config()
        logger.info(f"Set default {provider_type} provider: {provider_name}")
    
    def get_default_providers(self) -> Dict[str, str]:
        """Get default providers configuration"""
        return self.config["default_providers"].copy()
    
    def get_provider_config_for_langchain(self, provider_type: str, provider_name: str = None) -> Dict[str, Any]:
        """
        Get provider configuration formatted for LangChain service initialization
        
        Args:
            provider_type: Type of provider ("llm" or "search")
            provider_name: Optional specific provider name
            
        Returns:
            Configuration dictionary for LangChain service
        """
        if provider_type == "llm":
            if provider_name:
                if provider_name in self.config["llm_providers"]:
                    return {provider_name: self.config["llm_providers"][provider_name]}
                else:
                    return {}
            else:
                # Return all enabled LLM providers
                return {
                    name: config
                    for name, config in self.config["llm_providers"].items()
                    if config.get("enabled", True)
                }
        
        elif provider_type == "search":
            search_config = {}
            
            # Traditional search providers
            if self.config["search_providers"].get("serpapi", {}).get("enabled"):
                search_config["serpapi_key"] = self.config["search_providers"]["serpapi"]["api_key"]
            
            if self.config["search_providers"].get("tavily", {}).get("enabled"):
                search_config["tavily_key"] = self.config["search_providers"]["tavily"]["api_key"]
            
            # LangChain search tools settings
            search_config["enable_langchain_tools"] = True
            search_config["enabled_tools"] = [
                name for name, config in self.config["search_providers"].items()
                if config.get("enabled", True) and name in ["duckduckgo", "wikipedia", "pubmed"]
            ]
            
            return search_config
        
        return {}
    
    def validate_provider_config(self, provider_config: Dict[str, Any]) -> List[str]:
        """
        Validate provider configuration and return list of errors
        
        Args:
            provider_config: Provider configuration dictionary
            
        Returns:
            List of validation errors
        """
        errors = []
        
        # Required fields
        if not provider_config.get("model", ""):
            errors.append("Model name is required")
        
        api_type = provider_config.get("api_type", "")
        if not api_type:
            errors.append("API type is required")
        elif api_type not in ["openai", "anthropic", "ollama", "openai_compatible"]:
            errors.append(f"Unsupported API type: {api_type}")
        
        # API key validation (except for Ollama)
        if api_type != "ollama" and not provider_config.get("api_key", ""):
            errors.append("API key is required (except for Ollama)")
        
        # URL validation
        base_url = provider_config.get("base_url", "")
        if base_url and not (base_url.startswith("http://") or base_url.startswith("https://")):
            errors.append("Base URL must start with http:// or https://")
        
        return errors
    
    def mask_api_key(self, api_key: str) -> str:
        """Mask API key for display purposes"""
        if not api_key or len(api_key) < 8:
            return api_key
        
        if api_key.startswith("gAAAAA"):
            # Already encrypted
            return "***ENCRYPTED***"
        
        # Show first 4 and last 4 characters
        return f"{api_key[:4]}{'*' * (len(api_key) - 8)}{api_key[-4:]}"
    
    def export_config(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """
        Export configuration (optionally with sensitive data)
        
        Args:
            include_sensitive: Whether to include API keys and sensitive data
            
        Returns:
            Configuration dictionary
        """
        export_config = self.config.copy()
        
        if not include_sensitive:
            # Mask API keys
            for provider_name, provider_config in export_config.get("llm_providers", {}).items():
                if "api_key" in provider_config:
                    provider_config["api_key"] = self.mask_api_key(provider_config["api_key"])
            
            for provider_name, provider_config in export_config.get("search_providers", {}).items():
                if "api_key" in provider_config:
                    provider_config["api_key"] = self.mask_api_key(provider_config["api_key"])
        
        return export_config
    
    def initialize_default_search_tools(self):
        """Initialize default search tool MCP servers"""
        default_tools = {
            "web_search": {
                "command": "python",
                "args": ["-c", "import sys; print('Mock web search tool')"],
                "env": {},
                "values": {
                    "name": "web_search",
                    "description": "Web search functionality",
                    "tools": [
                        {
                            "name": "search",
                            "description": "Search the web for information",
                            "input_schema": {
                                "type": "object",
                                "properties": {
                                    "query": {"type": "string", "description": "Search query"}
                                },
                                "required": ["query"]
                            }
                        }
                    ]
                },
                "enabled": True
            },
            "wikipedia_search": {
                "command": "python", 
                "args": ["-c", "import sys; print('Mock Wikipedia search tool')"],
                "env": {},
                "values": {
                    "name": "wikipedia_search",
                    "description": "Wikipedia search functionality",
                    "tools": [
                        {
                            "name": "search",
                            "description": "Search Wikipedia for information",
                            "input_schema": {
                                "type": "object",
                                "properties": {
                                    "query": {"type": "string", "description": "Search query"}
                                },
                                "required": ["query"]
                            }
                        }
                    ]
                },
                "enabled": True
            },
            "document_analysis": {
                "command": "python",
                "args": ["-c", "import sys; print('Mock document analysis tool')"],
                "env": {},
                "values": {
                    "name": "document_analysis", 
                    "description": "Document analysis and processing",
                    "tools": [
                        {
                            "name": "analyze",
                            "description": "Analyze document content",
                            "input_schema": {
                                "type": "object",
                                "properties": {
                                    "document": {"type": "string", "description": "Document content or path"}
                                },
                                "required": ["document"]
                            }
                        }
                    ]
                },
                "enabled": True
            }
        }
        
        # Add default tools to configuration
        for tool_name, tool_config in default_tools.items():
            self.config["mcp_servers"][tool_name] = tool_config
        
        self._save_config()
        logger.info("Initialized default search tools")
    
    def import_config(self, config_data: Dict[str, Any], overwrite: bool = False):
        """
        Import configuration data
        
        Args:
            config_data: Configuration dictionary to import
            overwrite: Whether to overwrite existing configuration
        """
        if overwrite:
            self.config = self._get_default_config()
        
        # Import LLM providers
        if "llm_providers" in config_data:
            for name, provider_config in config_data["llm_providers"].items():
                if overwrite or name not in self.config["llm_providers"]:
                    self.config["llm_providers"][name] = provider_config
        
        # Import search providers
        if "search_providers" in config_data:
            for name, provider_config in config_data["search_providers"].items():
                if overwrite or name not in self.config["search_providers"]:
                    self.config["search_providers"][name] = provider_config
        
        # Import MCP servers
        if "mcp_servers" in config_data:
            for name, server_config in config_data["mcp_servers"].items():
                if overwrite or name not in self.config["mcp_servers"]:
                    self.config["mcp_servers"][name] = server_config
        
        # Import LangChain settings
        if "langchain_settings" in config_data:
            if overwrite:
                self.config["langchain_settings"] = config_data["langchain_settings"]
            else:
                self.config["langchain_settings"].update(config_data["langchain_settings"])
        
        self._save_config()
        logger.info("Configuration imported successfully")

# Global configuration service instance
_langchain_config_service: Optional[LangChainConfigService] = None

def get_langchain_config_service(config_file_path: str = "./data/config.json") -> LangChainConfigService:
    """
    Get or create global LangChain configuration service instance
    
    Args:
        config_file_path: Path to configuration file
        
    Returns:
        LangChainConfigService instance
    """
    global _langchain_config_service
    
    if _langchain_config_service is None:
        _langchain_config_service = LangChainConfigService(config_file_path)
    
    return _langchain_config_service