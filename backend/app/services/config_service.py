"""
Configuration management service with encryption support
"""
import json
import os
from typing import Dict, Any, Optional
from pathlib import Path
from ..core.encryption import encrypt_value, decrypt_value


def mask_api_key(api_key: str) -> str:
    """
    Mask API key for display purposes
    Shows first 4 and last 4 characters, masks the rest
    """
    if not api_key or len(api_key) < 8:
        return "••••••••"
    
    # Show first 4 and last 4 characters
    return f"{api_key[:4]}{'•' * (len(api_key) - 8)}{api_key[-4:]}"


class ConfigService:
    """Service for managing encrypted configuration"""
    
    def __init__(self, config_path: str = None):
        """
        Initialize config service
        
        Args:
            config_path: Path to config file. Defaults to data/config.json
        """
        if config_path is None:
            # Default to data/config.json
            # Calculate backend root from this file: backend/app/services/config_service.py
            BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
            data_dir = BACKEND_ROOT / "data"
            data_dir.mkdir(exist_ok=True)
            config_path = str(data_dir / "config.json")
        
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self):
        """Load configuration from file"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
                self._config = self._get_default_config()
        else:
            self._config = self._get_default_config()
            self._save_config()
    
    def _save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")
            raise
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration structure"""
        return {
            "llm_providers": {},
            "default_provider": "",
            "search_providers": {
                "serpapi": {
                    "api_key": "",
                    "enabled": False
                },
                "tavily": {
                    "api_key": "",
                    "enabled": False
                }
            },
            "default_search_provider": "mcp",
            "mcpServers": {}
        }
    
    def get_config(self) -> Dict[str, Any]:
        """Get full configuration (with decrypted sensitive values)"""
        config_copy = json.loads(json.dumps(self._config))  # Deep copy
        
        # Decrypt LLM provider API keys
        if "llm_providers" in config_copy:
            for provider_name, provider_config in config_copy["llm_providers"].items():
                if "api_key" in provider_config and provider_config["api_key"]:
                    encrypted_key = provider_config["api_key"]
                    # Check if it's actually encrypted (starts with gAAAAA)
                    if encrypted_key.startswith("gAAAAA"):
                        try:
                            decrypted_key = decrypt_value(encrypted_key)
                            if decrypted_key:
                                provider_config["api_key"] = decrypted_key
                            else:
                                # Decryption returned empty, set to empty
                                import logging
                                logging.warning(f"Decryption returned empty for LLM provider {provider_name}")
                                provider_config["api_key"] = ""
                        except Exception as e:
                            # If decryption fails, set to empty to avoid using encrypted key
                            import logging
                            logging.error(f"Failed to decrypt API key for LLM provider {provider_name}: {e}")
                            provider_config["api_key"] = ""
                    # else: key is not encrypted, use as-is
        
        # Decrypt search provider API keys
        if "search_providers" in config_copy:
            for provider_name, provider_config in config_copy["search_providers"].items():
                if "api_key" in provider_config and provider_config["api_key"]:
                    encrypted_key = provider_config["api_key"]
                    # Check if it's actually encrypted (starts with gAAAAA)
                    if encrypted_key.startswith("gAAAAA"):
                        try:
                            decrypted_key = decrypt_value(encrypted_key)
                            if decrypted_key:
                                provider_config["api_key"] = decrypted_key
                            else:
                                # Decryption returned empty, set to empty
                                import logging
                                logging.warning(f"Decryption returned empty for search provider {provider_name}")
                                provider_config["api_key"] = ""
                        except Exception as e:
                            # If decryption fails, set to empty to avoid using encrypted key
                            import logging
                            logging.error(f"Failed to decrypt API key for search provider {provider_name}: {e}")
                            provider_config["api_key"] = ""
                    # else: key is not encrypted, use as-is
        
        # Decrypt MCP server environment variables
        if "mcpServers" in config_copy:
            for server_name, server_config in config_copy["mcpServers"].items():
                if "env" in server_config:
                    for key, value in server_config["env"].items():
                        if value:
                            try:
                                decrypted_value = decrypt_value(value)
                                if decrypted_value and not decrypted_value.startswith("ENC:"):
                                    server_config["env"][key] = decrypted_value
                            except Exception as e:
                                # If decryption fails, keep the encrypted value as is
                                import logging
                                logging.warning(f"Failed to decrypt environment variable {key} for MCP server {server_name}: {e}")
                                pass
        
        return config_copy
    
    def update_config(self, config: Dict[str, Any]):
        """
        Update configuration (encrypts sensitive values before saving)
        
        Args:
            config: Configuration dictionary with plain text sensitive values
        """
        config_copy = json.loads(json.dumps(config))  # Deep copy
        
        # Encrypt LLM provider API keys
        if "llm_providers" in config_copy:
            for provider_name, provider_config in config_copy["llm_providers"].items():
                if "api_key" in provider_config and provider_config["api_key"]:
                    provider_config["api_key"] = encrypt_value(provider_config["api_key"])
        
        # Encrypt search provider API keys
        if "search_providers" in config_copy:
            for provider_name, provider_config in config_copy["search_providers"].items():
                if "api_key" in provider_config and provider_config["api_key"]:
                    provider_config["api_key"] = encrypt_value(provider_config["api_key"])
        
        # Encrypt MCP server environment variables
        if "mcpServers" in config_copy:
            for server_name, server_config in config_copy["mcpServers"].items():
                if "env" in server_config:
                    for key, value in server_config["env"].items():
                        if value:
                            server_config["env"][key] = encrypt_value(value)
        
        self._config = config_copy
        self._save_config()
    
    def get_llm_providers(self) -> Dict[str, Any]:
        """Get all LLM providers with decrypted API keys"""
        try:
            config = self.get_config()
            providers = config.get("llm_providers", {})
            
            # Return all providers (don't filter by enabled status)
            # The frontend needs to see all providers to display them
            
            # Log provider count for debugging
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"Loaded {len(providers)} LLM providers")
            
            return providers
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error getting LLM providers: {e}")
            # Return empty dict if there's an error, so the API doesn't crash
            return {}
    
    def add_llm_provider(
        self,
        provider_name: str,
        api_key: str,
        base_url: str,
        model: str,
        api_type: str = "openai",
        enabled: bool = True
    ):
        """Add or update an LLM provider"""
        if "llm_providers" not in self._config:
            self._config["llm_providers"] = {}
        
        # Get existing provider to preserve current API key if not updating
        existing_provider = self._config["llm_providers"].get(provider_name, {})
        
        # Only encrypt the API key if it's provided and different from existing
        encrypted_key = existing_provider.get("api_key", "")
        if api_key and api_key.strip():
            # If the API key is different from the existing one, encrypt it
            existing_decrypted = ""
            try:
                if existing_provider.get("api_key"):
                    existing_decrypted = decrypt_value(existing_provider["api_key"])
            except:
                existing_decrypted = ""
            
            if api_key != existing_decrypted:
                encrypted_key = encrypt_value(api_key)
        elif not api_key.strip():
            # If API key is empty, keep the existing one
            pass
        
        self._config["llm_providers"][provider_name] = {
            "api_key": encrypted_key,
            "base_url": base_url,
            "model": model,
            "api_type": api_type,
            "enabled": enabled
        }
        
        # Set as default if it's the first provider
        if not self._config.get("default_provider"):
            self._config["default_provider"] = provider_name
        
        self._save_config()
    
    def remove_llm_provider(self, provider_name: str):
        """Remove an LLM provider"""
        if "llm_providers" in self._config and provider_name in self._config["llm_providers"]:
            del self._config["llm_providers"][provider_name]
            
            # Update default if removed provider was default
            if self._config.get("default_provider") == provider_name:
                remaining = list(self._config["llm_providers"].keys())
                self._config["default_provider"] = remaining[0] if remaining else ""
            
            self._save_config()
    
    def set_default_provider(self, provider_name: str):
        """Set default LLM provider"""
        if provider_name in self._config.get("llm_providers", {}):
            self._config["default_provider"] = provider_name
            self._save_config()
    
    def get_default_provider(self) -> Optional[str]:
        """Get default LLM provider name"""
        return self._config.get("default_provider")
    
    def get_search_providers(self) -> Dict[str, Any]:

        """Get search providers with decrypted API keys"""

        try:

            config = self.get_config()

            return config.get("search_providers", {})

        except Exception as e:

            import logging

            logging.error(f"Error getting search providers: {e}")

            # Return empty dict if there's an error, so the API doesn't crash

            return {}
    
    def update_search_provider(
        self,
        provider_name: str,
        api_key: str,
        enabled: bool = True
    ):
        """Update search provider configuration"""
        if "search_providers" not in self._config:
            self._config["search_providers"] = {}
        
        # Get existing provider to preserve current API key if not updating
        existing_provider = self._config["search_providers"].get(provider_name, {})
        
        # Only encrypt the API key if it's provided and different from existing
        encrypted_key = existing_provider.get("api_key", "")
        if api_key and api_key.strip():
            # If the API key is different from the existing one, encrypt it
            existing_decrypted = ""
            try:
                if existing_provider.get("api_key"):
                    existing_decrypted = decrypt_value(existing_provider["api_key"])
            except:
                existing_decrypted = ""
            
            if api_key != existing_decrypted:
                encrypted_key = encrypt_value(api_key)
        elif not api_key.strip():
            # If API key is empty, keep the existing one
            pass
        
        # Update the provider
        self._config["search_providers"][provider_name] = {
            "api_key": encrypted_key,
            "enabled": enabled
        }
        
        self._save_config()
    
    def get_mcp_servers(self) -> Dict[str, Any]:

        """Get MCP servers configuration with decrypted env vars"""

        try:

            config = self.get_config()

            # Try both camelCase (legacy/frontend) and snake_case (stored in file)
            return config.get("mcpServers", config.get("mcp_servers", {}))

        except Exception as e:

            import logging

            logging.error(f"Error getting MCP servers: {e}")

            # Return empty dict if there's an error, so the API doesn't crash

            return {}
    
    def update_mcp_servers(self, mcp_servers: Dict[str, Any]):
        """Update MCP servers configuration"""
        # Encrypt environment variables
        mcp_copy = json.loads(json.dumps(mcp_servers))
        
        for server_name, server_config in mcp_copy.items():
            if "env" in server_config:
                for key, value in server_config["env"].items():
                    if value:
                        server_config["env"][key] = encrypt_value(value)
        
        self._config["mcpServers"] = mcp_copy
        self._save_config()
    
    def validate_config(self) -> tuple[bool, list[str]]:
        """
        Validate configuration structure
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required top-level keys
        required_keys = ["llm_providers", "search_providers", "mcpServers"]
        for key in required_keys:
            if key not in self._config:
                errors.append(f"Missing required key: {key}")
        
        # Validate LLM providers
        if "llm_providers" in self._config:
            for name, provider in self._config["llm_providers"].items():
                if "api_key" not in provider:
                    errors.append(f"LLM provider '{name}' missing api_key")
                if "model" not in provider:
                    errors.append(f"LLM provider '{name}' missing model")
                if "api_type" not in provider:
                    errors.append(f"LLM provider '{name}' missing api_type")
                elif provider["api_type"] not in ["openai", "anthropic"]:
                    errors.append(f"LLM provider '{name}' has invalid api_type: {provider['api_type']}")
        
        # Validate MCP servers
        if "mcpServers" in self._config:
            for name, server in self._config["mcpServers"].items():
                if "command" not in server:
                    errors.append(f"MCP server '{name}' missing command")
                if "args" not in server:
                    errors.append(f"MCP server '{name}' missing args")
        
        return len(errors) == 0, errors


# Global config service instance
_config_service: Optional[ConfigService] = None


def get_config_service() -> ConfigService:
    """Get global config service instance"""
    global _config_service
    if _config_service is None:
        _config_service = ConfigService()
    return _config_service
