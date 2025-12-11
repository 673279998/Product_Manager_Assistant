"""
Configuration management API endpoints - LangChain Enhanced
"""
from fastapi import APIRouter, HTTPException, status
from typing import Dict, Any, List, Optional
import logging
import asyncio
import json
import os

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
from ..services.langchain_integration_service import get_langchain_integration_service
from ..services.langchain_config_service import get_langchain_config_service
from ..services.langchain_llm_service import LangChainLLMException
from ..services.langchain_mcp_service import MCPException as LangChainMCPException

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/config", tags=["configuration"])


# ============================================================================
# LangChain Configuration Endpoints
# ============================================================================

@router.get("/langchain/status")
async def get_langchain_status():
    """
    获取LangChain服务状态
    
    Returns:
        LangChain services initialization status and capabilities
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if integration_service.initialized:
            return {
                "status": "initialized",
                "services": {
                    "llm": "active",
                    "mcp": "active", 
                    "search": "active",
                    "analysis": "active",
                    "config": "active"
                },
                "features": {
                    "structured_output": True,
                    "agent_analysis": True,
                    "chain_processing": True,
                    "tool_integration": True,
                    "multi_provider_support": True
                },
                "providers": {
                    "llm_count": len(integration_service.llm_service.providers),
                    "mcp_tools": len(integration_service.mcp_service.tools) if integration_service.mcp_service else 0,
                    "search_providers": integration_service.search_service.get_available_providers()
                }
            }
        else:
            return {
                "status": "not_initialized",
                "message": "LangChain services not properly initialized",
                "services": {
                    "llm": "inactive",
                    "mcp": "inactive",
                    "search": "inactive", 
                    "analysis": "inactive",
                    "config": "inactive"
                }
            }
            
    except Exception as e:
        logger.error(f"Failed to get LangChain status: {e}")
        return {
            "status": "error",
            "message": f"Failed to get status: {str(e)}"
        }


# ============================================================================
# LLM Provider Configuration Endpoints - LangChain Enhanced
# ============================================================================

@router.get("/llm", response_model=LLMProvidersListResponse)
async def get_llm_providers():
    """
    获取所有配置的LLM提供商 - LangChain Enhanced
    
    返回提供商列表和配置（API密钥已隐藏）
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        providers = await integration_service.llm_service.list_providers()
        default_provider = integration_service.llm_service.get_default_provider()
        
        return LLMProvidersListResponse(
            providers=providers,
            default_provider=default_provider,
            total_count=len(providers),
            langchain_features=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get LLM providers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get LLM providers: {str(e)}"
        )


@router.post("/llm", response_model=LLMProviderResponse)
async def create_llm_provider(
    provider_config: LLMProviderConfig
):
    """
    创建新的LLM提供商配置 - LangChain Enhanced
    
    使用LangChain的统一LLM接口配置多个提供商
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        # Add provider using LangChain
        provider = await integration_service.llm_service.add_provider(
            provider_name=provider_config.provider_name,
            api_key=provider_config.api_key,
            api_base=provider_config.base_url,
            api_type=provider_config.api_type,
            model=provider_config.model
        )
        
        return LLMProviderResponse(
            provider_name=provider_config.provider_name,
            base_url=provider_config.base_url,
            model=provider_config.model,
            api_type=provider_config.api_type,
            enabled=provider_config.enabled,
            has_api_key=bool(provider_config.api_key),
            api_key_masked="*" * 8 + provider_config.api_key[-4:] if provider_config.api_key else ""
        )
        
    except LangChainLLMException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to create LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create LLM provider: {str(e)}"
        )


@router.put("/llm/{provider_name}", response_model=LLMProviderResponse)
async def update_llm_provider(
    provider_name: str,
    provider_update: LLMProviderUpdate
):
    """
    更新LLM提供商配置 - LangChain Enhanced
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        # Update provider using LangChain
        provider = await integration_service.llm_service.update_provider(
            provider_name=provider_name,
            **provider_update.dict(exclude_unset=True)
        )
        
        return LLMProviderResponse(
            provider_name=provider_name,
            base_url=provider_update.base_url or "http://localhost:8000/v1",
            model=provider_update.model,
            api_type=provider_update.api_type,
            enabled=provider_update.enabled,
            has_api_key=bool(provider_update.api_key),
            api_key_masked="*" * 8 + provider_update.api_key[-4:] if provider_update.api_key else ""
        )
        
    except LangChainLLMException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if "not found" in str(e).lower() else status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to update LLM provider {provider_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update LLM provider: {str(e)}"
        )


@router.delete("/llm/{provider_name}", response_model=SuccessResponse)
async def delete_llm_provider(provider_name: str):
    """
    删除LLM提供商配置 - LangChain Enhanced
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        # Delete provider using LangChain
        await integration_service.llm_service.remove_provider(provider_name)
        
        return SuccessResponse(
            success=True,
            message=f"LLM provider '{provider_name}' deleted successfully"
        )
        
    except LangChainLLMException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if "not found" in str(e).lower() else status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to delete LLM provider {provider_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete LLM provider: {str(e)}"
        )


@router.post("/llm/validate", response_model=LLMProviderValidateResponse)
async def validate_llm_provider_config(
    request: LLMProviderValidateRequest
):
    """
    验证LLM提供商配置 - 用于添加新提供商前的验证
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        # Test the provider configuration by temporarily adding it
        test_provider_name = f"test_{request.provider_name}_{id(request)}"
        
        try:
            # Temporarily add the provider for testing
            await integration_service.llm_service.add_provider(
                provider_name=test_provider_name,
                api_key=request.api_key,
                api_base=request.base_url,
                api_type=request.api_type,
                model=request.model
            )
            
            # Test with a simple prompt
            test_result = await integration_service.llm_service.test_provider(test_provider_name)
            
            # Clean up test provider
            await integration_service.llm_service.remove_provider(test_provider_name)
            
            return LLMProviderValidateResponse(
                valid=test_result.get("status") == "success",
                message=test_result.get("message", "Validation completed"),
                error=test_result.get("error") if test_result.get("status") != "success" else None
            )
            
        except Exception as test_error:
            # Clean up test provider if it was added
            try:
                await integration_service.llm_service.remove_provider(test_provider_name)
            except:
                pass
            
            return LLMProviderValidateResponse(
                valid=False,
                message="Validation failed",
                error=str(test_error)
            )
        
    except Exception as e:
        logger.error(f"Failed to validate LLM provider config: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate LLM provider: {str(e)}"
        )


@router.post("/llm/{provider_name}/validate", response_model=LLMProviderValidateResponse)
async def validate_existing_llm_provider(
    provider_name: str,
    request: LLMProviderValidateRequest
):
    """
    验证LLM提供商配置 - 用于验证已存在的提供商
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        # Validate existing provider
        test_result = await integration_service.llm_service.test_provider(provider_name)
        
        return LLMProviderValidateResponse(
            valid=test_result.get("status") == "success",
            message=test_result.get("message", "Validation completed"),
            error=test_result.get("error") if test_result.get("status") != "success" else None
        )
        
    except Exception as e:
        logger.error(f"Failed to validate LLM provider {provider_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate LLM provider: {str(e)}"
        )


@router.post("/llm/set-default", response_model=SuccessResponse)
async def set_default_llm_provider(request: SetDefaultProviderRequest):
    """
    设置默认LLM提供商 - LangChain Enhanced
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        # Set default provider using LangChain
        await integration_service.llm_service.set_default_provider(request.provider_name)
        
        return SuccessResponse(
            success=True,
            message=f"Default LLM provider set to '{request.provider_name}'"
        )
        
    except LangChainLLMException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if "not found" in str(e).lower() else status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to set default LLM provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to set default LLM provider: {str(e)}"
        )


# ============================================================================
# Search Provider Configuration Endpoints - LangChain Enhanced  
# ============================================================================

@router.get("/search", response_model=SearchProvidersListResponse)
async def get_search_providers():
    """
    获取搜索提供商配置 - LangChain Enhanced
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            # Fallback to legacy config service
            config_service = get_config_service()
            providers = config_service.get_search_providers()
            return SearchProvidersListResponse(
                providers=providers,
                default_search_provider="serpapi" if providers else "auto"
            )
        
        providers_data = integration_service.search_service.get_available_providers()
        
        # Convert dictionary to SearchProviderResponse list
        provider_list = []
        for provider_name, provider_info in providers_data.items():
            provider_list.append(SearchProviderResponse(
                provider_name=provider_name,
                enabled=provider_info.get("available", True),
                has_api_key=True,  # Assume API key is configured if available
                api_key_masked="***"  # Masked for security
            ))
        
        # Determine default provider
        default_provider = "serpapi" if provider_list else "auto"
        
        return SearchProvidersListResponse(
            providers=provider_list,
            default_search_provider=default_provider
        )
        
    except Exception as e:
        logger.error(f"Failed to get search providers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get search providers: {str(e)}"
        )


@router.post("/search", response_model=SuccessResponse)
async def update_search_provider(
    provider_config: SearchProviderConfig
):
    """
    Update search provider configuration - LangChain Enhanced
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        # Update provider using LangChain Config Service
        integration_service.config_service.update_langchain_search_provider(
            provider_name=provider_config.provider_name,
            enabled=provider_config.enabled,
            api_key=provider_config.api_key
        )
        
        # Re-initialize search service to apply changes
        await integration_service.reinitialize_service("search")
        
        return SuccessResponse(
            success=True,
            message=f"Search provider '{provider_config.provider_name}' updated successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to update search provider: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update search provider: {str(e)}"
        )


@router.post("/search/test", response_model=SuccessResponse)
async def test_search_provider(
    provider_config: SearchProviderConfig
):
    """
    Test search provider connection
    """
    try:
        # Create a temporary search service with the provided config
        from ..services.langchain_search_service import LangChainSearchService
        
        # Handle masked API keys
        api_key = provider_config.api_key
        # Check for various masking characters or empty key
        if not api_key or "•" in api_key or "***" in api_key or api_key == "******":
             # Try to get from saved config
             try:
                 config_service = get_config_service()
                 saved_config = config_service.get_config()
                 saved_providers = saved_config.get("search_providers", {})
                 if provider_config.provider_name in saved_providers:
                     saved_key = saved_providers[provider_config.provider_name].get("api_key", "")
                     if saved_key:
                         api_key = saved_key
                         logger.info(f"Using saved API key for {provider_config.provider_name} test")
             except Exception as e:
                 logger.warning(f"Failed to retrieve saved key for testing: {e}")

        serpapi_key = api_key if provider_config.provider_name == "serpapi" else None
        tavily_key = api_key if provider_config.provider_name == "tavily" else None
        
        # We don't need MCP for this test
        temp_service = LangChainSearchService(
            serpapi_key=serpapi_key,
            tavily_key=tavily_key,
            enable_langchain_tools=False
        )
        
        # Perform a simple search
        await temp_service.search(
            query="test",
            provider=provider_config.provider_name,
            num_results=1
        )
        
        return SuccessResponse(
            success=True,
            message=f"Successfully connected to {provider_config.provider_name}"
        )
        
    except Exception as e:
        logger.error(f"Failed to test search provider: {e}")
        return SuccessResponse(
            success=False,
            message=f"Connection failed: {str(e)}"
        )


# ============================================================================
# MCP Configuration Endpoints - LangChain Enhanced
# ============================================================================

@router.get("/mcp", response_model=MCPServersListResponse)
async def get_mcp_servers():
    """
    Get MCP servers configuration
    """
    try:
        integration_service = get_langchain_integration_service()
        
        # Try to initialize if needed, but don't fail if it fails
        if not integration_service.initialized:
            try:
                await integration_service.initialize()
            except Exception as e:
                logger.warning(f"Service initialization failed during get: {e}")
        
        # Get config service - fallback to direct access if integration service not ready
        if integration_service.config_service:
            config_service = integration_service.config_service
        else:
            config_service = get_langchain_config_service()
            
        mcp_config = config_service.config.get("mcp_servers", {})
        
        servers = {}
        
        # 1. First populate with configured servers (marked as disconnected initially)
        for name, config in mcp_config.items():
            if not config.get("enabled", True):
                continue
                
            servers[name] = {
                "server_name": name,
                "command": config.get("command"),
                "args": config.get("args", []),
                "tools": [],
                "status": "disconnected",
                "tool_count": 0
            }
        
        # 2. Get active tools and update status/tools if service is available
        mcp_service = integration_service.mcp_service
        if mcp_service:
            try:
                tools = await mcp_service.list_tools()
                
                for tool_name, tool_info in tools.items():
                    # Handle both dict and object (dataclass)
                    if hasattr(tool_info, "server_name"):
                        server_name = tool_info.server_name
                        description = tool_info.description
                        schema = tool_info.input_schema
                    elif isinstance(tool_info, dict):
                        server_name = tool_info.get("server_name") or tool_info.get("server", "unknown")
                        description = tool_info.get("description", "")
                        schema = tool_info.get("input_schema") or tool_info.get("schema", {})
                    else:
                        server_name = "unknown"
                        description = str(tool_info)
                        schema = {}

                    # Skip mock tools (server_name starts with "mock_")
                    if server_name.startswith("mock_"):
                        continue

                    # If this server wasn't in config, add it now
                    if server_name not in servers:
                        # Try to find if it matches a config by values.name
                        matched_config = None
                        for conf_name, conf in mcp_config.items():
                            if conf.get("values", {}).get("name") == server_name:
                                matched_config = conf
                                break
                        
                        command = matched_config.get("command") if matched_config else None
                        args = matched_config.get("args") if matched_config else []
                        
                        servers[server_name] = {
                            "server_name": server_name,
                            "command": command,
                            "args": args,
                            "tools": [],
                            "status": "connected",
                            "tool_count": 0
                        }
                    else:
                        # It was in config, so mark it as connected
                        servers[server_name]["status"] = "connected"
                    
                    servers[server_name]["tools"].append({
                        "name": tool_name,
                        "description": description,
                        "schema": schema
                    })
                    servers[server_name]["tool_count"] += 1
            except Exception as e:
                logger.error(f"Failed to list tools from MCP service: {e}")
        
        return MCPServersListResponse(
            servers=list(servers.values()),
            total_count=len(servers),
            langchain_features=["tool_integration", "auto_discovery"]
        )
        
    except Exception as e:
        logger.error(f"Failed to get MCP servers: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get MCP servers: {str(e)}"
        )


@router.post("/mcp/test", response_model=MCPServerTestResponse)
async def test_mcp_server_connection(request: MCPServerTestRequest):
    """
    测试MCP服务器连接 - LangChain Enhanced
    """
    try:
        # Get server configuration
        config_service = get_langchain_config_service()
        mcp_config = config_service.config.get("mcp_servers", {})
        
        if request.server_name not in mcp_config:
            return MCPServerTestResponse(
                success=False,
                message=f"Server '{request.server_name}' not found in configuration",
                tools_count=0
            )
        
        server_config = mcp_config[request.server_name]
        
        # Check if tools are defined in configuration
        tools_defined = server_config.get("values", {}).get("tools", [])
        tools_count_from_config = len(tools_defined)
        
        # Check if this is a mock server
        command = server_config.get("command", "")
        args = server_config.get("args", [])
        
        # For mock servers (like web_search, wikipedia_search, document_analysis)
        # that use python -c "print('Mock ...')", we can't actually test them
        if command == "python" and args and len(args) >= 2 and "Mock" in args[1]:
            message = f"Mock server '{request.server_name}' found (simulated implementation)"
            if tools_count_from_config == 0:
                message += " (tools not defined in configuration)"
            return MCPServerTestResponse(
                success=True,
                message=message,
                tools_count=tools_count_from_config
            )
        
        # For real MCP servers, try to execute the command
        import subprocess
        import asyncio
        
        # Build command list
        # On Windows, try to add .cmd extension for npx/uvx commands if needed
        import sys
        if sys.platform == "win32":
            # For common Node.js commands, try both .cmd and plain versions
            if command in ["npx", "uvx"]:
                # First try with .cmd extension (Windows command script)
                import shutil
                cmd_with_ext = f"{command}.cmd"
                if shutil.which(cmd_with_ext) is not None:
                    command = cmd_with_ext
                    logger.info(f"Using Windows command: {command}")
                elif shutil.which(command) is None:
                    # Command not found in PATH, provide helpful error
                    raise FileNotFoundError(
                        f"Command '{command}' not found. On Windows, ensure Node.js is installed "
                        f"and added to PATH, or use the full path to {command}.cmd"
                    )
        
        cmd_list = [command] + args
        
        try:
            # Try to run the command with a timeout
            process = await asyncio.create_subprocess_exec(
                *cmd_list,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env={**os.environ, **server_config.get("env", {})}
            )
            
            # Wait for a short time to see if it starts
            try:
                stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=5.0)
                exit_code = process.returncode
                
                if exit_code == 0:
                    message = f"Server '{request.server_name}' started successfully"
                    # For real MCP servers, tools are discovered via MCP protocol, not from configuration
                    if tools_count_from_config > 0:
                        message += f" ({tools_count_from_config} tools defined in configuration)"
                    else:
                        message += " (tools will be discovered via MCP protocol when connected)"
                    
                    return MCPServerTestResponse(
                        success=True,
                        message=message,
                        tools_count=tools_count_from_config
                    )
                else:
                    error_msg = stderr.decode('utf-8', errors='ignore') if stderr else stdout.decode('utf-8', errors='ignore')
                    return MCPServerTestResponse(
                        success=False,
                        message=f"Server failed with exit code {exit_code}: {error_msg[:100]}",
                        tools_count=tools_count_from_config
                    )
                    
            except asyncio.TimeoutError:
                # Process is still running (which is good for MCP servers)
                process.terminate()
                await asyncio.sleep(0.5)
                if process.returncode is None:
                    process.kill()
                
                message = f"Server '{request.server_name}' started (process is running)"
                # For real MCP servers, tools are discovered via MCP protocol, not from configuration
                if tools_count_from_config > 0:
                    message += f" ({tools_count_from_config} tools defined in configuration)"
                else:
                    message += " (tools will be discovered via MCP protocol when connected)"
                
                return MCPServerTestResponse(
                    success=True,
                    message=message,
                    tools_count=tools_count_from_config
                )
                
        except FileNotFoundError as e:
            # Use the exception message which may contain more detailed information
            error_msg = str(e)
            if not error_msg or error_msg.startswith("[Errno 2]"):
                # Default message, provide more helpful info
                if command in ["npx", "npm", "node"]:
                    error_msg = f"Command '{command}' not found. Please install Node.js and ensure it's in your PATH."
                elif command == "uvx":
                    error_msg = f"Command '{command}' not found. Please install uv (pip install uv) and ensure it's in your PATH."
                elif command == "python":
                    error_msg = f"Command '{command}' not found. Python may not be installed or not in PATH."
                else:
                    error_msg = f"Command '{command}' not found. Please ensure the command is installed and available in PATH."
            
            return MCPServerTestResponse(
                success=False,
                message=error_msg,
                tools_count=tools_count_from_config
            )
        except Exception as e:
            return MCPServerTestResponse(
                success=False,
                message=f"Failed to start server: {str(e)}",
                tools_count=tools_count_from_config
            )
        
    except Exception as e:
        logger.error(f"Failed to test MCP server {request.server_name}: {e}")
        return MCPServerTestResponse(
            success=False,
            message=f"Connection failed: {str(e)}",
            error=str(e)
        )


@router.get("/mcp/tools", response_model=MCPToolsListResponse)
async def get_mcp_tools():
    """
    获取MCP工具列表 - LangChain Enhanced
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            return MCPToolsListResponse(
                tools=[],
                total_count=0
            )
        
        mcp_service = integration_service.mcp_service
        if not mcp_service:
            return MCPToolsListResponse(
                tools=[],
                total_count=0
            )
        
        # Get MCP tools
        tools = await mcp_service.list_tools()
        tool_list = []
        
        for tool_name, tool_info in tools.items():
            tool_list.append(MCPToolInfo(
                server=tool_info.server_name,
                name=tool_name,
                description=tool_info.description,
                inputSchema=tool_info.input_schema
            ))
        
        return MCPToolsListResponse(
            tools=tool_list,
            total_count=len(tool_list),
            langchain_features=["structured_tool_info", "availability_check"]
        )
        
    except Exception as e:
        logger.error(f"Failed to get MCP tools: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get MCP tools: {str(e)}"
        )


@router.get("/tools")
async def get_available_tools():
    """
    获取所有可用工具列表 - 统一工具端点
    返回所有类型的工具：MCP工具、LangChain工具等
    """
    try:
        integration_service = get_langchain_integration_service()
        
        tools_response = {
            "tools": [],
            "total_count": 0,
            "categories": {
                "mcp_tools": [],
                "search_tools": [],
                "langchain_tools": []
            },
            "status": "uninitialized"
        }
        
        if not integration_service.initialized:
            # 返回默认工具
            default_tools = [
                {
                    "name": "web_search",
                    "description": "Web search functionality",
                    "category": "search",
                    "provider": "builtin",
                    "parameters": {
                        "query": {"type": "string", "description": "Search query"}
                    }
                },
                {
                    "name": "wikipedia_search", 
                    "description": "Wikipedia search functionality",
                    "category": "search",
                    "provider": "langchain",
                    "parameters": {
                        "query": {"type": "string", "description": "Search query"}
                    }
                },
                {
                    "name": "document_analysis",
                    "description": "Document analysis and processing",
                    "category": "analysis",
                    "provider": "builtin",
                    "parameters": {
                        "document": {"type": "string", "description": "Document content or path"}
                    }
                }
            ]
            
            tools_response["tools"] = default_tools
            tools_response["total_count"] = len(default_tools)
            tools_response["status"] = "basic_tools"
            return tools_response
        
        # 获取MCP工具
        if integration_service.mcp_service:
            try:
                mcp_tools = await integration_service.mcp_service.list_tools()
                for tool_name, tool_info in mcp_tools.items():
                    tool_data = {
                        "name": tool_name,
                        "description": tool_info.description,
                        "category": "mcp",
                        "provider": tool_info.server_name,
                        "parameters": tool_info.input_schema,
                        "available": tool_info.available
                    }
                    tools_response["categories"]["mcp_tools"].append(tool_data)
                    tools_response["tools"].append(tool_data)
            except Exception as e:
                logger.warning(f"Failed to get MCP tools: {e}")
        
        # 获取搜索工具
        if integration_service.search_service:
            try:
                # 获取LangChain搜索工具
                search_tools = getattr(integration_service.search_service, 'langchain_tools', {})
                for tool_name in search_tools.keys():
                    tool_data = {
                        "name": tool_name,
                        "description": f"LangChain {tool_name} search tool",
                        "category": "search",
                        "provider": "langchain",
                        "parameters": {}
                    }
                    tools_response["categories"]["search_tools"].append(tool_data)
                    tools_response["tools"].append(tool_data)
            except Exception as e:
                logger.warning(f"Failed to get search tools: {e}")
        
        # 获取其他LangChain工具
        if integration_service.analysis_service:
            try:
                # 这里可以添加分析工具
                analysis_tools = [
                    {
                        "name": "food_nutrition_analysis",
                        "description": "Analyze food product nutrition",
                        "category": "analysis",
                        "provider": "langchain",
                        "parameters": {"product_info": {"type": "string"}}
                    },
                    {
                        "name": "market_analysis",
                        "description": "Perform market trend analysis", 
                        "category": "analysis",
                        "provider": "langchain",
                        "parameters": {"query": {"type": "string"}}
                    }
                ]
                
                for tool_data in analysis_tools:
                    tools_response["categories"]["langchain_tools"].append(tool_data)
                    tools_response["tools"].append(tool_data)
            except Exception as e:
                logger.warning(f"Failed to get analysis tools: {e}")
        
        tools_response["total_count"] = len(tools_response["tools"])
        tools_response["status"] = "fully_initialized"
        
        return tools_response
        
    except Exception as e:
        logger.error(f"Failed to get available tools: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get available tools: {str(e)}"
        )


@router.post("/mcp", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_mcp_server(server_data: Dict[str, Any]):
    """
    Create MCP server configuration
    """
    try:
        integration_service = get_langchain_integration_service()
        
        # Ensure service is initialized
        if not integration_service.initialized:
            try:
                await integration_service.initialize()
            except Exception as e:
                logger.warning(f"Service initialization failed during creation: {e}")
        
        server_name = server_data.get("server_name")
        if not server_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="server_name is required"
            )

        # Use config service from integration service if available, else fallback
        if integration_service.config_service:
            config_service = integration_service.config_service
        else:
            config_service = get_langchain_config_service()
            
        # Add to config
        config_service.add_mcp_server(
            server_name=server_name,
            command=server_data.get("command", ""),
            args=server_data.get("args", []),
            env=server_data.get("env", {}),
            enabled=server_data.get("enabled", True)
        )
        
        # Reinitialize MCP service with new configuration
        if integration_service.initialized:
            await integration_service.reinitialize_service("mcp")
        
        return SuccessResponse(
            success=True,
            message=f"MCP server '{server_name}' created successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create MCP server: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create MCP server: {str(e)}"
        )


@router.put("/mcp/{server_name}", response_model=SuccessResponse)
async def update_mcp_server(server_name: str, server_data: Dict[str, Any]):
    """
    更新MCP服务器配置 - LangChain Enhanced
    """
    try:
        # Get langchain config service and update MCP server
        langchain_config_service = get_langchain_config_service()
        
        # Get current config
        current_config = langchain_config_service.get_mcp_servers()
        if server_name not in current_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"MCP server '{server_name}' not found"
            )
        
        # Update configuration (ensure JSON serializable)
        updated_config = current_config[server_name].copy()
        updated_config.update(server_data)
        
        # Ensure all values are JSON serializable
        if "args" in updated_config and hasattr(updated_config["args"], "__iter__"):
            updated_config["args"] = list(updated_config["args"])
        if "env" in updated_config and not isinstance(updated_config["env"], dict):
            updated_config["env"] = {}
        if "values" in updated_config and not isinstance(updated_config["values"], dict):
            updated_config["values"] = {}
            
        # Update in config service
        langchain_config_service.config["mcp_servers"][server_name] = updated_config
        langchain_config_service._save_config()
        
        # Reinitialize MCP service with new configuration
        integration_service = get_langchain_integration_service()
        await integration_service.reinitialize_service("mcp")
        
        logger.info(f"Successfully updated MCP server: {server_name}")
        
        return SuccessResponse(
            success=True,
            message=f"MCP server '{server_name}' updated successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update MCP server '{server_name}': {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update MCP server: {str(e)}"
        )


@router.post("/mcp/batch", response_model=SuccessResponse)
async def update_mcp_servers_batch(config_data: MCPServersConfig):
    """
    Batch update MCP servers configuration
    """
    try:
        integration_service = get_langchain_integration_service()
        
        # Ensure service is initialized
        if not integration_service.initialized:
             try:
                await integration_service.initialize()
             except Exception as e:
                logger.warning(f"Service initialization failed during update: {e}")
             
        # Update servers using LangChain Config Service
        if integration_service.config_service:
            config_service = integration_service.config_service
        else:
             config_service = get_langchain_config_service()
        
        # Convert Pydantic models to dicts
        servers_dict = {}
        for name, config in config_data.mcpServers.items():
            servers_dict[name] = config.dict()
            
        config_service.update_mcp_servers(servers_dict)
        
        # Re-initialize MCP service to apply changes
        if integration_service.initialized:
            await integration_service.reinitialize_service("mcp")
        
        return SuccessResponse(
            success=True,
            message=f"Updated {len(servers_dict)} MCP servers"
        )
        
    except Exception as e:
        logger.error(f"Failed to update MCP servers batch: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update MCP servers: {str(e)}"
        )


@router.delete("/mcp/{server_name}", response_model=SuccessResponse)
async def delete_mcp_server(server_name: str):
    """
    删除MCP服务器配置 - LangChain Enhanced
    """
    try:
        # Get langchain config service
        langchain_config_service = get_langchain_config_service()
        
        # Get current config
        current_config = langchain_config_service.get_mcp_servers()
        if server_name not in current_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"MCP server '{server_name}' not found"
            )
        
        # Remove from config
        langchain_config_service.delete_mcp_server(server_name)
        
        # Reinitialize MCP service with new configuration
        integration_service = get_langchain_integration_service()
        await integration_service.reinitialize_service("mcp")
        
        logger.info(f"Successfully deleted MCP server: {server_name}")
        
        return SuccessResponse(
            success=True,
            message=f"MCP server '{server_name}' deleted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete MCP server '{server_name}': {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete MCP server: {str(e)}"
        )


# ============================================================================
# Legacy Configuration Endpoints (for backward compatibility)
# ============================================================================

@router.get("/legacy/status")
async def get_legacy_status():
    """
    获取传统配置状态（向后兼容）
    """
    try:
        config_service = get_config_service()
        config = config_service.get_config()
        
        return {
            "status": "available",
            "config_exists": bool(config),
            "migration_recommended": True,
            "new_api_available": "/api/langchain/config/*"
        }
        
    except Exception as e:
        logger.error(f"Failed to get legacy status: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


@router.get("/info")
async def get_config_info():
    """
    获取配置系统信息
    
    Returns:
        Configuration system capabilities and migration status
    """
    try:
        integration_service = get_langchain_integration_service()
        langchain_available = integration_service.initialized if integration_service else False
        
        return {
            "system": {
                "version": "2.0.0",
                "framework": "LangChain Enhanced",
                "migration_complete": True
            },
            "apis": {
                "langchain": {
                    "base_path": "/api/langchain/config/*",
                    "features": ["multi_provider", "structured_output", "agent_integration"],
                    "status": "active" if langchain_available else "inactive"
                },
                "legacy": {
                    "base_path": "/api/config/*", 
                    "features": ["basic_config", "backward_compatibility"],
                    "status": "deprecated"
                }
            },
            "recommendations": [
                "Use LangChain API for new features",
                "Migrate existing configurations to LangChain format",
                "Legacy API will be removed in future versions"
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to get config info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get config info: {str(e)}"
        )