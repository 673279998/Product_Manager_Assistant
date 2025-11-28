"""
LangChain-enhanced Configuration API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict, Any, List
import logging

from ..schemas import (
    SuccessResponse,
    ErrorResponse,
)
from ..services.langchain_integration_service import get_langchain_integration_service
# mask_api_key will be called through the config service instance

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/langchain/config", tags=["langchain-configuration"])

# ============================================================================
# LangChain LLM Provider Configuration Endpoints
# ============================================================================

@router.get("/llm", response_model=Dict[str, Any])
async def get_langchain_llm_providers():
    """Get all configured LangChain LLM providers"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        providers = config_service.get_langchain_llm_providers()
        default_provider = config_service.get_default_providers().get("llm", "")
        
        return {
            "providers": providers,
            "default_provider": default_provider,
            "count": len(providers)
        }
    except Exception as e:
        logger.error(f"Error getting LangChain LLM providers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get LLM providers: {str(e)}"
        )

@router.post("/llm", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def add_langchain_llm_provider(provider_data: Dict[str, Any]):
    """Add or update a LangChain LLM provider"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        
        # Extract provider data
        provider_name = provider_data.get("provider_name")
        if not provider_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="provider_name is required"
            )
        
        # Validate provider configuration
        errors = config_service.validate_provider_config(provider_data)
        if errors:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"validation_errors": errors}
            )
        
        # Add provider
        config_service.add_langchain_llm_provider(
            provider_name=provider_name,
            api_key=provider_data.get("api_key", ""),
            base_url=provider_data.get("base_url", ""),
            model=provider_data.get("model", ""),
            api_type=provider_data.get("api_type", "openai"),
            enabled=provider_data.get("enabled", True),
            temperature=provider_data.get("temperature", 0.7),
            max_tokens=provider_data.get("max_tokens", 2000),
            timeout=provider_data.get("timeout", 60)
        )
        
        # Reinitialize LLM service with new configuration
        await integration_service.reinitialize_service("llm")
        
        return SuccessResponse(message=f"LangChain LLM provider '{provider_name}' added successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding LangChain LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add LLM provider: {str(e)}"
        )

@router.delete("/llm/{provider_name}", response_model=SuccessResponse)
async def delete_langchain_llm_provider(provider_name: str):
    """Delete a LangChain LLM provider"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        
        # Remove provider from configuration
        if provider_name in config_service.config["llm_providers"]:
            del config_service.config["llm_providers"][provider_name]
            config_service._save_config()
            
            # Reinitialize LLM service
            await integration_service.reinitialize_service("llm")
            
            return SuccessResponse(message=f"LangChain LLM provider '{provider_name}' deleted successfully")
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Provider '{provider_name}' not found"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting LangChain LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete LLM provider: {str(e)}"
        )

@router.post("/llm/{provider_name}/test", response_model=Dict[str, Any])
async def test_langchain_llm_provider(provider_name: str):
    """Test a LangChain LLM provider"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        llm_service = integration_service.get_llm_service()
        
        if not llm_service.is_provider_available(provider_name):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Provider '{provider_name}' not configured"
            )
        
        # Test the provider
        result = await llm_service.test_provider(provider_name)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error testing LangChain LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to test LLM provider: {str(e)}"
        )

@router.post("/llm/{provider_name}/set-default", response_model=SuccessResponse)
async def set_default_langchain_llm_provider(provider_name: str):
    """Set default LangChain LLM provider"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        
        # Check if provider exists
        if provider_name not in config_service.config["llm_providers"]:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Provider '{provider_name}' not found"
            )
        
        config_service.set_default_provider("llm", provider_name)
        
        return SuccessResponse(message=f"Default LLM provider set to '{provider_name}'")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting default LangChain LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set default provider: {str(e)}"
        )

# ============================================================================
# LangChain Search Provider Configuration Endpoints
# ============================================================================

@router.get("/search", response_model=Dict[str, Any])
async def get_langchain_search_providers():
    """Get all configured LangChain search providers"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        providers = config_service.get_langchain_search_providers()
        default_provider = config_service.get_default_providers().get("search", "auto")
        
        return {
            "providers": providers,
            "default_provider": default_provider,
            "count": len(providers)
        }
    except Exception as e:
        logger.error(f"Error getting LangChain search providers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get search providers: {str(e)}"
        )

@router.post("/search/{provider_name}", response_model=SuccessResponse)
async def update_langchain_search_provider(provider_name: str, provider_data: Dict[str, Any]):
    """Update a LangChain search provider configuration"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        
        enabled = provider_data.get("enabled", True)
        api_key = provider_data.get("api_key", "")
        
        config_service.update_langchain_search_provider(
            provider_name=provider_name,
            enabled=enabled,
            api_key=api_key
        )
        
        # Reinitialize search service with new configuration
        await integration_service.reinitialize_service("search")
        
        return SuccessResponse(message=f"Search provider '{provider_name}' updated successfully")
        
    except Exception as e:
        logger.error(f"Error updating LangChain search provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update search provider: {str(e)}"
        )

# ============================================================================
# LangChain Settings Endpoints
# ============================================================================

@router.get("/settings", response_model=Dict[str, Any])
async def get_langchain_settings():
    """Get LangChain-specific settings"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        settings = config_service.get_langchain_settings()
        
        return settings
        
    except Exception as e:
        logger.error(f"Error getting LangChain settings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get LangChain settings: {str(e)}"
        )

@router.post("/settings", response_model=SuccessResponse)
async def update_langchain_settings(settings_data: Dict[str, Any]):
    """Update LangChain-specific settings"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        config_service.update_langchain_settings(settings_data)
        
        # Reinitialize affected services based on settings
        if any(key in settings_data for key in ["enable_agents", "enable_structured_outputs"]):
            await integration_service.reinitialize_service("analysis")
        
        return SuccessResponse(message="LangChain settings updated successfully")
        
    except Exception as e:
        logger.error(f"Error updating LangChain settings: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update LangChain settings: {str(e)}"
        )

# ============================================================================
# Service Health and Status Endpoints
# ============================================================================

@router.get("/health", response_model=Dict[str, Any])
async def get_langchain_service_health():
    """Get health status of all LangChain services"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        health_status = await integration_service.health_check()
        return health_status
        
    except Exception as e:
        logger.error(f"Error getting LangChain service health: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get service health: {str(e)}"
        )

@router.get("/status", response_model=Dict[str, Any])
async def get_langchain_service_info():
    """Get information about LangChain services"""
    try:
        integration_service = get_langchain_integration_service()
        service_info = integration_service.get_service_info()
        
        return service_info
        
    except Exception as e:
        logger.error(f"Error getting LangChain service info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get service info: {str(e)}"
        )

@router.post("/reinitialize", response_model=SuccessResponse)
async def reinitialize_langchain_services(service_name: str = None):
    """Reinitialize LangChain services"""
    try:
        integration_service = get_langchain_integration_service()
        
        if service_name:
            # Reinitialize specific service
            await integration_service.reinitialize_service(service_name)
            return SuccessResponse(message=f"Service '{service_name}' reinitialized successfully")
        else:
            # Reinitialize all services
            await integration_service.initialize(force_reinitialize=True)
            return SuccessResponse(message="All LangChain services reinitialized successfully")
            
    except Exception as e:
        logger.error(f"Error reinitializing LangChain services: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to reinitialize services: {str(e)}"
        )

# ============================================================================
# MCP Server Configuration Endpoints
# ============================================================================

@router.get("/mcp", response_model=Dict[str, Any])
async def get_langchain_mcp_servers():
    """Get all configured MCP servers"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        mcp_servers = config_service.get_mcp_servers()
        
        # Get server status if MCP service is available
        server_status = {}
        if integration_service.get_mcp_service():
            mcp_service = integration_service.get_mcp_service()
            server_status = mcp_service.mcp_client.get_all_server_status()
        
        return {
            "servers": mcp_servers,
            "server_status": server_status,
            "count": len(mcp_servers)
        }
        
    except Exception as e:
        logger.error(f"Error getting MCP servers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get MCP servers: {str(e)}"
        )

@router.post("/mcp", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def add_langchain_mcp_server(server_data: Dict[str, Any]):
    """Add or update an MCP server"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        
        server_name = server_data.get("server_name")
        if not server_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="server_name is required"
            )
        
        config_service.add_mcp_server(
            server_name=server_name,
            command=server_data.get("command", ""),
            args=server_data.get("args", []),
            env=server_data.get("env", {}),
            enabled=server_data.get("enabled", True)
        )
        
        # Reinitialize MCP service with new configuration
        await integration_service.reinitialize_service("mcp")
        
        return SuccessResponse(message=f"MCP server '{server_name}' added successfully")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding MCP server: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add MCP server: {str(e)}"
        )

@router.get("/mcp/tools", response_model=Dict[str, Any])
async def get_langchain_mcp_tools():
    """Get all available MCP tools"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        mcp_service = integration_service.get_mcp_service()
        if not mcp_service:
            return {"tools": [], "message": "MCP service not configured"}
        
        tools_info = mcp_service.get_tools_info()
        search_tools_info = mcp_service.get_search_tools_info()
        
        return {
            "all_tools": tools_info,
            "search_tools": search_tools_info,
            "total_tools": len(tools_info),
            "search_tools_count": len(search_tools_info)
        }
        
    except Exception as e:
        logger.error(f"Error getting MCP tools: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get MCP tools: {str(e)}"
        )

# ============================================================================
# Configuration Import/Export Endpoints
# ============================================================================

@router.get("/export", response_model=Dict[str, Any])
async def export_langchain_config(include_sensitive: bool = False):
    """Export LangChain configuration"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        config_data = config_service.export_config(include_sensitive=include_sensitive)
        
        return {
            "config": config_data,
            "exported_at": "2025-11-28T00:00:00Z",  # Use actual timestamp
            "includes_sensitive": include_sensitive
        }
        
    except Exception as e:
        logger.error(f"Error exporting LangChain config: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to export config: {str(e)}"
        )

@router.post("/import", response_model=SuccessResponse)
async def import_langchain_config(config_data: Dict[str, Any], overwrite: bool = False):
    """Import LangChain configuration"""
    try:
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        config_service = integration_service.get_config_service()
        config_service.import_config(config_data, overwrite=overwrite)
        
        # Reinitialize all services with new configuration
        await integration_service.initialize(force_reinitialize=True)
        
        return SuccessResponse(message="LangChain configuration imported successfully")
        
    except Exception as e:
        logger.error(f"Error importing LangChain config: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to import config: {str(e)}"
        )