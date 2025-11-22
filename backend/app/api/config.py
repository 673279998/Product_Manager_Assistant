"""
Configuration management API endpoints
"""
from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any
import logging
import asyncio

from ..schemas import (
    LLMProviderConfig,
    LLMProviderUpdate,
    LLMProviderResponse,
    LLMProvidersListResponse,
    LLMProviderValidateRequest,
    LLMProviderValidateResponse,
    SetDefaultProviderRequest,
    SearchProviderConfig,
    SearchProviderResponse,
    SearchProvidersListResponse,
    MCPServersConfig,
    MCPServerResponse,
    MCPServersListResponse,
    MCPToolsListResponse,
    MCPToolInfo,
    MCPServerTestRequest,
    MCPServerTestResponse,
    SuccessResponse,
    ErrorResponse,
)
from ..services.config_service import get_config_service
from ..services.llm_service import LLMService, LLMAPIException
from ..services.mcp_client import get_mcp_client, MCPException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/config", tags=["configuration"])


# ============================================================================
# LLM Provider Configuration Endpoints
# ============================================================================

@router.get("/llm", response_model=LLMProvidersListResponse)
async def get_llm_providers():
    """
    Get all configured LLM providers
    
    Returns list of providers with their configurations (API keys are masked)
    """
    try:
        config_service = get_config_service()
        providers = config_service.get_llm_providers()
        default_provider = config_service.get_default_provider()
        
        # Import mask function
        from ..services.config_service import mask_api_key
        
        provider_list = []
        for name, config in providers.items():
            api_key = config.get("api_key", "")
            provider_list.append(LLMProviderResponse(
                provider_name=name,
                base_url=config.get("base_url", ""),
                model=config.get("model", ""),
                api_type=config.get("api_type", "openai"),
                enabled=config.get("enabled", True),
                has_api_key=bool(api_key),
                api_key_masked=mask_api_key(api_key) if api_key else ""
            ))
        
        return LLMProvidersListResponse(
            providers=provider_list,
            default_provider=default_provider
        )
    except Exception as e:
        logger.error(f"Error getting LLM providers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get LLM providers: {str(e)}"
        )


@router.post("/llm", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def add_llm_provider(provider: LLMProviderConfig):
    """
    Add or update an LLM provider configuration
    
    If a provider with the same name exists, it will be updated.
    """
    try:
        config_service = get_config_service()
        
        # Add the provider
        config_service.add_llm_provider(
            provider_name=provider.provider_name,
            api_key=provider.api_key,
            base_url=provider.base_url,
            model=provider.model,
            api_type=provider.api_type,
            enabled=provider.enabled
        )
        
        logger.info(f"Added/updated LLM provider: {provider.provider_name}")
        
        return SuccessResponse(
            success=True,
            message=f"LLM provider '{provider.provider_name}' configured successfully"
        )
    except Exception as e:
        logger.error(f"Error adding LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add LLM provider: {str(e)}"
        )


@router.put("/llm/{provider_name}", response_model=SuccessResponse)
async def update_llm_provider(provider_name: str, provider_update: LLMProviderUpdate):
    """
    Update an existing LLM provider configuration
    
    Only provided fields will be updated.
    """
    try:
        config_service = get_config_service()
        providers = config_service.get_llm_providers()
        
        if provider_name not in providers:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"LLM provider '{provider_name}' not found"
            )
        
        # Get existing config
        existing_config = providers[provider_name]
        
        # Update only provided fields
        updated_config = {
            "api_key": provider_update.api_key if provider_update.api_key is not None else existing_config.get("api_key"),
            "base_url": provider_update.base_url if provider_update.base_url is not None else existing_config.get("base_url"),
            "model": provider_update.model if provider_update.model is not None else existing_config.get("model"),
            "api_type": provider_update.api_type if provider_update.api_type is not None else existing_config.get("api_type"),
            "enabled": provider_update.enabled if provider_update.enabled is not None else existing_config.get("enabled", True)
        }
        
        # Update the provider
        config_service.add_llm_provider(
            provider_name=provider_name,
            api_key=updated_config["api_key"],
            base_url=updated_config["base_url"],
            model=updated_config["model"],
            api_type=updated_config["api_type"],
            enabled=updated_config["enabled"]
        )
        
        logger.info(f"Updated LLM provider: {provider_name}")
        
        return SuccessResponse(
            success=True,
            message=f"LLM provider '{provider_name}' updated successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update LLM provider: {str(e)}"
        )


@router.delete("/llm/{provider_name}", response_model=SuccessResponse)
async def delete_llm_provider(provider_name: str):
    """
    Delete an LLM provider configuration
    """
    try:
        config_service = get_config_service()
        providers = config_service.get_llm_providers()
        
        if provider_name not in providers:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"LLM provider '{provider_name}' not found"
            )
        
        config_service.remove_llm_provider(provider_name)
        
        logger.info(f"Deleted LLM provider: {provider_name}")
        
        return SuccessResponse(
            success=True,
            message=f"LLM provider '{provider_name}' deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete LLM provider: {str(e)}"
        )


@router.post("/llm/default", response_model=SuccessResponse)
async def set_default_llm_provider(request: SetDefaultProviderRequest):
    """
    Set the default LLM provider
    """
    try:
        config_service = get_config_service()
        providers = config_service.get_llm_providers()
        
        if request.provider_name not in providers:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"LLM provider '{request.provider_name}' not found"
            )
        
        config_service.set_default_provider(request.provider_name)
        
        logger.info(f"Set default LLM provider: {request.provider_name}")
        
        return SuccessResponse(
            success=True,
            message=f"Default LLM provider set to '{request.provider_name}'"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting default LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set default LLM provider: {str(e)}"
        )


@router.post("/llm/validate", response_model=LLMProviderValidateResponse)
async def validate_llm_provider(request: LLMProviderValidateRequest):
    """
    Validate an LLM provider API key by making a test API call
    
    This endpoint tests the connection without saving the configuration.
    """
    try:
        # Create a temporary LLM service with the provided config
        temp_config = {
            request.provider_name: {
                "api_key": request.api_key,
                "base_url": request.base_url,
                "model": request.model,
                "api_type": request.api_type,
                "enabled": True
            }
        }
        
        llm_service = LLMService(temp_config)
        
        # Make a simple test call
        test_prompt = "Hello, this is a test. Please respond with 'OK'."
        
        try:
            response = await llm_service.generate(
                prompt=test_prompt,
                provider_name=request.provider_name,
                temperature=0.1,
                max_tokens=10
            )
            
            logger.info(f"Successfully validated LLM provider: {request.provider_name}")
            
            return LLMProviderValidateResponse(
                valid=True,
                message=f"API key validated successfully. Model responded: {response[:50]}..."
            )
        except LLMAPIException as e:
            logger.warning(f"LLM API validation failed for {request.provider_name}: {e}")
            return LLMProviderValidateResponse(
                valid=False,
                message="API key validation failed",
                error=str(e)
            )
    except Exception as e:
        logger.error(f"Error validating LLM provider: {e}")
        return LLMProviderValidateResponse(
            valid=False,
            message="Validation error",
            error=str(e)
        )


# ============================================================================
# Search Provider Configuration Endpoints
# ============================================================================

@router.get("/search", response_model=SearchProvidersListResponse)
async def get_search_providers():
    """
    Get all configured search providers
    """
    try:
        config_service = get_config_service()
        providers = config_service.get_search_providers()
        config = config_service.get_config()
        
        # Import mask function
        from ..services.config_service import mask_api_key
        
        provider_list = []
        for name, config_data in providers.items():
            api_key = config_data.get("api_key", "")
            provider_list.append(SearchProviderResponse(
                provider_name=name,
                enabled=config_data.get("enabled", False),
                has_api_key=bool(api_key),
                api_key_masked=mask_api_key(api_key) if api_key else ""
            ))
        
        return SearchProvidersListResponse(
            providers=provider_list,
            default_search_provider=config.get("default_search_provider", "mcp")
        )
    except Exception as e:
        logger.error(f"Error getting search providers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get search providers: {str(e)}"
        )


@router.post("/search", response_model=SuccessResponse)
async def update_search_provider(provider: SearchProviderConfig):
    """
    Update a search provider configuration (SerpAPI or Tavily)
    """
    try:
        config_service = get_config_service()
        
        config_service.update_search_provider(
            provider_name=provider.provider_name,
            api_key=provider.api_key,
            enabled=provider.enabled
        )
        
        logger.info(f"Updated search provider: {provider.provider_name}")
        
        return SuccessResponse(
            success=True,
            message=f"Search provider '{provider.provider_name}' configured successfully",
            error=""
        )
    except Exception as e:
        logger.error(f"Error updating search provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update search provider: {str(e)}"
        )


@router.post("/search/test", response_model=SuccessResponse)
async def test_search_provider(provider: SearchProviderConfig):
    """
    Test a search provider configuration (SerpAPI or Tavily)
    
    This endpoint tests the connection without saving the configuration.
    """
    try:
        config_service = get_config_service()
        
        # Test based on provider type
        if provider.provider_name == "serpapi":
            # Test SerpAPI
            try:
                # Check if API key is provided
                if not provider.api_key:
                    return SuccessResponse(
                        success=False,
                        message="SerpAPI connection test failed",
                        error="No API key provided"
                    )
                
                # Try to import serpapi
                try:
                    import serpapi
                except ImportError:
                    logger.warning("SerpAPI library not installed")
                    return SuccessResponse(
                        success=False,
                        message="SerpAPI library not installed",
                        error="Please install SerpAPI library: pip install serpapi"
                    )
                
                # Try to make a test API call
                results = serpapi.search({
                    "q": "test query",
                    "api_key": provider.api_key,
                    "num": 1
                })
                
                logger.info(f"Successfully tested SerpAPI provider")
                
                return SuccessResponse(
                    success=True,
                    message="SerpAPI connection test successful",
                    error=""
                )
            except Exception as e:
                logger.warning(f"SerpAPI test failed: {e}")
                return SuccessResponse(
                    success=False,
                    message="SerpAPI connection test failed",
                    error=str(e)
                )
        
        elif provider.provider_name == "tavily":
            # Test Tavily
            try:
                # Check if API key is provided
                if not provider.api_key:
                    return SuccessResponse(
                        success=False,
                        message="Tavily API connection test failed",
                        error="No API key provided"
                    )
                
                # Try to import tavily
                try:
                    from tavily import TavilyClient
                except ImportError:
                    logger.warning("Tavily library not installed")
                    return SuccessResponse(
                        success=False,
                        message="Tavily library not installed",
                        error="Please install Tavily library: pip install tavily"
                    )
                
                # Try to make a test API call
                client = TavilyClient(api_key=provider.api_key)
                response = client.search(query="test query", max_results=1)
                
                logger.info(f"Successfully tested Tavily provider")
                
                return SuccessResponse(
                    success=True,
                    message="Tavily API connection test successful",
                    error=""
                )
            except Exception as e:
                logger.warning(f"Tavily test failed: {e}")
                return SuccessResponse(
                    success=False,
                    message="Tavily API connection test failed",
                    error=str(e)
                )
        
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported search provider: {provider.provider_name}"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error testing search provider: {e}")
        return SuccessResponse(
            success=False,
            message="Search provider test failed",
            error=str(e)
        )


# ============================================================================
# MCP Server Configuration Endpoints
# ============================================================================

@router.get("/mcp", response_model=MCPServersListResponse)
async def get_mcp_servers():
    """
    Get all configured MCP servers and their connection status
    """
    try:
        config_service = get_config_service()
        mcp_servers = config_service.get_mcp_servers()
        
        # Get MCP client to check status
        mcp_client = get_mcp_client(mcp_servers)
        
        server_list = []
        for name, config in mcp_servers.items():
            status_str = "unknown"
            if mcp_client:
                status_str = mcp_client.get_server_status(name)
            
            server_list.append(MCPServerResponse(
                server_name=name,
                command=config.get("command", ""),
                args=config.get("args", []),
                status=status_str
            ))
        
        return MCPServersListResponse(servers=server_list)
    except Exception as e:
        logger.error(f"Error getting MCP servers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get MCP servers: {str(e)}"
        )


@router.post("/mcp", response_model=SuccessResponse)
async def update_mcp_servers(config: MCPServersConfig):
    """
    Update MCP servers configuration
    
    This replaces the entire MCP servers configuration.
    """
    try:
        config_service = get_config_service()
        
        # Convert Pydantic models to dict
        mcp_servers_dict = {}
        for server_name, server_config in config.mcpServers.items():
            mcp_servers_dict[server_name] = {
                "command": server_config.command,
                "args": server_config.args,
                "env": server_config.env or {},
                "values": server_config.values or {}
            }
        
        config_service.update_mcp_servers(mcp_servers_dict)
        
        # Reinitialize MCP client with new config
        get_mcp_client(mcp_servers_dict)
        
        logger.info(f"Updated MCP servers configuration with {len(mcp_servers_dict)} server(s)")
        
        return SuccessResponse(
            success=True,
            message=f"MCP servers configuration updated successfully"
        )
    except Exception as e:
        logger.error(f"Error updating MCP servers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update MCP servers: {str(e)}"
        )


@router.get("/mcp/tools", response_model=MCPToolsListResponse)
async def list_mcp_tools():
    """
    List all available tools from all configured MCP servers
    
    This endpoint connects to all MCP servers and retrieves their tool lists.
    """
    try:
        config_service = get_config_service()
        mcp_servers = config_service.get_mcp_servers()
        
        if not mcp_servers:
            return MCPToolsListResponse(tools=[])
        
        # Get or create MCP client
        mcp_client = get_mcp_client(mcp_servers)
        
        if not mcp_client:
            # MCP not available, return empty list instead of error
            logger.warning("MCP client not available")
            return MCPToolsListResponse(tools=[])
        
        # List all tools from all servers with timeout
        try:
            all_tools_dict = await asyncio.wait_for(
                mcp_client.list_all_tools(),
                timeout=60  # 60 seconds total timeout for all servers
            )
        except asyncio.TimeoutError:
            logger.warning("Timeout while listing MCP tools")
            return MCPToolsListResponse(tools=[])
        except Exception as e:
            # If MCP servers are not reachable, return empty list
            logger.warning(f"Could not connect to MCP servers: {e}")
            return MCPToolsListResponse(tools=[])
        
        # Convert to response format
        tools_list = []
        for server_name, tools in all_tools_dict.items():
            for tool in tools:
                tools_list.append(MCPToolInfo(
                    server=server_name,
                    name=tool["name"],
                    description=tool.get("description", ""),
                    inputSchema=tool.get("inputSchema", {})
                ))
        
        logger.info(f"Listed {len(tools_list)} tool(s) from {len(all_tools_dict)} MCP server(s)")
        
        return MCPToolsListResponse(tools=tools_list)
    except Exception as e:
        # Gracefully handle any errors by returning empty list
        logger.warning(f"Error listing MCP tools: {e}")
        return MCPToolsListResponse(tools=[])


@router.post("/mcp/test", response_model=MCPServerTestResponse)
async def test_mcp_server(request: MCPServerTestRequest):
    """
    Test connection to a specific MCP server
    
    This endpoint attempts to connect to the server and list its tools.
    """
    try:
        config_service = get_config_service()
        mcp_servers = config_service.get_mcp_servers()
        
        if request.server_name not in mcp_servers:
            return MCPServerTestResponse(
                success=False,
                message=f"MCP server '{request.server_name}' not found in configuration",
                error="Server not configured"
            )
        
        # Get or create MCP client
        mcp_client = get_mcp_client(mcp_servers)
        
        if not mcp_client:
            return MCPServerTestResponse(
                success=False,
                message="MCP client not available",
                error="MCP package not installed. Install with: pip install mcp"
            )
        
        # Try to connect and list tools with timeout
        try:
            tools = await asyncio.wait_for(
                mcp_client.list_tools(request.server_name),
                timeout=45  # 45 seconds timeout for single server test
            )
            
            logger.info(f"Successfully tested MCP server: {request.server_name}")
            
            return MCPServerTestResponse(
                success=True,
                message=f"Successfully connected to MCP server '{request.server_name}'",
                tools_count=len(tools)
            )
        except asyncio.TimeoutError:
            logger.warning(f"MCP server test timeout for {request.server_name}")
            return MCPServerTestResponse(
                success=False,
                message=f"Connection timeout for MCP server '{request.server_name}'",
                error="Connection timeout after 45 seconds"
            )
        except Exception as e:
            logger.warning(f"MCP server test failed for {request.server_name}: {e}")
            return MCPServerTestResponse(
                success=False,
                message=f"Failed to connect to MCP server '{request.server_name}'",
                error=str(e)
            )
    except Exception as e:
        logger.warning(f"Error testing MCP server: {e}")
        return MCPServerTestResponse(
            success=False,
            message="Test error",
            error=str(e)
        )
