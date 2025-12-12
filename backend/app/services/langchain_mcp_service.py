"""
LangChain-based MCP Service (Real Implementation)
Integration of MCP tools with LangChain framework using official mcp SDK
"""
from typing import Dict, Any, List, Optional, Union
import asyncio
import logging
from dataclasses import dataclass
from contextlib import AsyncExitStack
import os
import json

# LangChain imports
from langchain_core.tools import BaseTool, tool
from langchain_core.callbacks import AsyncCallbackHandler
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# MCP SDK imports
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    
# Import Config Service
from .config_service import get_config_service

# Define exceptions
class MCPException(Exception):
    """MCP-related exceptions"""
    pass

logger = logging.getLogger(__name__)

@dataclass
class MCPToolInfo:
    """Information about an MCP tool"""
    name: str
    description: str
    server_name: str
    input_schema: Dict[str, Any]
    available: bool = True

class LangChainMCPService:
    """
    LangChain MCP service using official MCP SDK
    """
    
    def __init__(self, mcp_client: Optional[Any] = None):
        """
        Initialize LangChain MCP service
        """
        self.tools: Dict[str, MCPToolInfo] = {}
        self.search_tools: Dict[str, MCPToolInfo] = {}
        self.exit_stack = AsyncExitStack()
        self.sessions: Dict[str, ClientSession] = {}
        self.initialized = False
        
        if not MCP_AVAILABLE:
            logger.warning("MCP library not found. MCP features will be disabled.")
            
        logger.info("Initialized LangChain MCP service")
    
    async def initialize_tools(self, server_names: Optional[List[str]] = None) -> Dict[str, MCPToolInfo]:
        """
        Discover and initialize MCP tools from configured servers
        """
        logger.info("MCP tool initialization started")
        
        if not MCP_AVAILABLE:
            logger.error("MCP library not installed")
            return {}

        # Don't close existing sessions if just adding/refreshing
        # But for now, simple re-init is safer to clear stale states
        if self.initialized:
            await self.cleanup()
            
        self.exit_stack = AsyncExitStack()
        self.tools.clear()
        self.search_tools.clear()
        
        # Get configuration
        config_service = get_config_service()
        # Ensure we get config with both snake_case and camelCase keys
        mcp_servers = config_service.get_mcp_servers()
        
        if not mcp_servers:
            logger.info("No MCP servers configured")
            return {}
            
        for name, config in mcp_servers.items():
            # Filter by server_names if provided
            if server_names and name not in server_names:
                continue
                
            if not config.get("enabled", True):
                continue
                
            try:
                command = config.get("command")
                args = config.get("args", [])
                env = config.get("env", {})
                
                # Handle Windows command issues
                # 1. npx/uvx need .cmd on Windows
                if os.name == 'nt':
                     if command in ['npx', 'uvx', 'npm'] and not command.endswith('.cmd'):
                         import shutil
                         cmd_path = shutil.which(f"{command}.cmd")
                         if cmd_path:
                             command = f"{command}.cmd"
                
                logger.info(f"Connecting to MCP server {name}: {command} {args}")
                
                server_params = StdioServerParameters(
                    command=command,
                    args=args,
                    env={**os.environ, **env} if env else None
                )
                
                # Enter contexts
                read, write = await self.exit_stack.enter_async_context(stdio_client(server_params))
                session = await self.exit_stack.enter_async_context(ClientSession(read, write))
                
                await session.initialize()
                self.sessions[name] = session
                
                # List tools
                result = await session.list_tools()
                logger.info(f"Connected to {name}, found {len(result.tools)} tools")
                
                for tool in result.tools:
                    tool_key = f"{name}.{tool.name}"
                    
                    # Store tool info
                    tool_info = MCPToolInfo(
                        name=tool.name,
                        description=tool.description or "",
                        server_name=name,
                        input_schema=tool.inputSchema,
                        available=True
                    )
                    self.tools[tool_key] = tool_info
                    
                    # Categorize as search tool if applicable
                    # Broaden search criteria
                    name_lower = tool.name.lower()
                    desc_lower = (tool.description or "").lower()
                    
                    # Keywords that indicate a tool can fetch/search/retrieve information
                    search_keywords = [
                        "search", "trend", "get", "fetch", "news", "rank", "list", 
                        "find", "query", "retrieve", "top", "hot"
                    ]
                    
                    if any(k in name_lower for k in search_keywords) or \
                       any(k in desc_lower for k in search_keywords):
                        self.search_tools[tool_key] = tool_info
                        
            except Exception as e:
                logger.error(f"Failed to connect to MCP server {name}: {e}")
        
        self.initialized = True
        logger.info(f"Total MCP tools initialized: {len(self.tools)}")
        return self.tools
    
    async def cleanup(self):
        """Clean up resources"""
        logger.info("Cleaning up MCP sessions")
        await self.exit_stack.aclose()
        self.sessions.clear()
        self.tools.clear()
        self.search_tools.clear()
        self.initialized = False

    async def list_tools(self) -> Dict[str, MCPToolInfo]:
        if not self.initialized:
            await self.initialize_tools()
        return self.tools.copy()
    
    async def get_search_tools(self) -> Dict[str, MCPToolInfo]:
        if not self.initialized:
            await self.initialize_tools()
        return self.search_tools.copy()
        
    def get_search_tools_info(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "server_name": tool.server_name,
                "available": tool.available
            }
            for tool in self.search_tools.values()
        ]

    def create_langchain_tools_list(self) -> List[BaseTool]:
        """
        Create a list of LangChain-compatible tools from MCP tools
        """
        langchain_tools = []
        
        for tool_key, tool_info in self.tools.items():
            # Create a dynamic tool class
            
            async def _tool_func(
                query: Optional[str] = None, 
                **kwargs
            ) -> str:
                # Merge query into kwargs if provided
                if query:
                    # Try to map query to the first string argument if not explicitly provided
                    props = tool_info.input_schema.get("properties", {})
                    if "query" in props:
                        kwargs["query"] = query
                    elif "q" in props:
                        kwargs["q"] = query
                    elif "text" in props:
                        kwargs["text"] = query
                    elif "topic" in props:
                        kwargs["topic"] = query
                    elif "category" in props:
                        kwargs["category"] = query
                    elif "search_query" in props:
                        kwargs["search_query"] = query
                    else:
                         # Fallback to first string arg
                         for prop_name, prop_def in props.items():
                             if prop_def.get("type") == "string":
                                 if prop_name not in kwargs:
                                     kwargs[prop_name] = query
                                 break
                
                # Special handling for known tools with required params
                if tool_info.name == "get-bbc-news" and "edition" not in kwargs:
                    kwargs["edition"] = "int"  # Default to International

                
                try:
                    result = await self.call_tool(tool_info.server_name, tool_info.name, **kwargs)
                    if result["success"]:
                        return result["result"]
                    else:
                        return f"Error: {result.get('error', 'Unknown error')}"
                except Exception as e:
                    return f"Exception: {str(e)}"

            # Create tool
            # Note: We need to define args_schema dynamically based on input_schema
            # For simplicity now, we'll just use the description with parameter info
            
            param_desc = []
            props = tool_info.input_schema.get("properties", {})
            required = tool_info.input_schema.get("required", [])
            
            for prop_name, prop_def in props.items():
                req_mark = "*" if prop_name in required else ""
                p_desc = prop_def.get('description', '')
                p_type = prop_def.get('type', 'string')
                param_desc.append(f"{prop_name}{req_mark} ({p_type}): {p_desc}")
            
            full_desc = f"{tool_info.description} (Server: {tool_info.server_name}). Parameters: {'; '.join(param_desc)}"
            
            tool = BaseTool(
                name=f"{tool_info.server_name}_{tool_info.name}",
                description=full_desc[:1024], # Limit description length
                func=None,
                coroutine=_tool_func
            )
            # Monkey patch _run to avoid NotImplementedError if called synchronously
            tool._run = lambda *args, **kwargs: "This tool is async only"
            
            langchain_tools.append(tool)
            
        return langchain_tools

    async def call_tool(
        self, 
        server_name: str, 
        tool_name: str, 
        **kwargs
    ) -> Dict[str, Any]:
        """
        Call an MCP tool
        """
        if not self.initialized:
            await self.initialize_tools()
            
        session = self.sessions.get(server_name)
        if not session:
            raise MCPException(f"Server {server_name} not connected")
            
        try:
            logger.info(f"Calling MCP tool {tool_name} on {server_name} with args: {kwargs}")
            result = await session.call_tool(tool_name, arguments=kwargs)
            
            # The result from MCP SDK call_tool is a CallToolResult
            # We need to extract content
            content = []
            if hasattr(result, 'content'):
                for item in result.content:
                    if hasattr(item, 'text'):
                        content.append(item.text)
                    else:
                        content.append(str(item))
            
            return {
                "success": True,
                "result": "\n".join(content),
                "server": server_name,
                "tool": tool_name,
                "args": kwargs
            }
            
        except Exception as e:
            logger.error(f"Failed to call MCP tool {tool_name}: {e}")
            raise MCPException(f"Tool execution failed: {str(e)}")

    async def search_with_mcp(
        self,
        query: str,
        max_results: int = 10,
        mcp_servers: Optional[List[str]] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Search using MCP search tools
        """
        results = []
        
        if not self.initialized:
            await self.initialize_tools()
            
        # Determine which tools to use
        tools_to_use = []
        for key, tool in self.search_tools.items():
            if mcp_servers and tool.server_name not in mcp_servers:
                continue
            tools_to_use.append(tool)
            
        if not tools_to_use:
            logger.warning("No MCP search tools available")
            return []
            
        logger.info(f"Executing MCP search for: {query} with {len(tools_to_use)} tools")
        
        # For trends-hub specifically, we might want to call specific tools based on query
        # But for generic search, we'll try to use relevant tools
        
        # Limit the number of tools to call to avoid timeout
        # Prioritize tools that seem relevant to the query
        
        count = 0
        for tool in tools_to_use:
            if count >= 5: # Limit to 5 tools max
                break
                
            try:
                # Prepare arguments
                args = {}
                props = tool.input_schema.get("properties", {})
                
                # Check if tool takes any arguments. If not, we can call it directly (e.g. get-trending)
                # If it takes arguments, we need to map the query
                
                if not props:
                    # No args needed
                    pass
                elif "query" in props:
                    args["query"] = query
                elif "keyword" in props:
                    args["keyword"] = query
                elif "q" in props:
                    args["q"] = query
                elif "text" in props:
                    args["text"] = query
                elif "topic" in props:
                    args["topic"] = query
                elif "search_query" in props:
                    args["search_query"] = query
                else:
                    # If tool requires args but we can't map query, check if there's a single required string arg
                    required = tool.input_schema.get("required", [])
                    if required and len(required) == 1:
                         # Use the single required argument
                         args[required[0]] = query
                    elif not required:
                        # No required args, but maybe optional ones we can use?
                        # Try to find a string argument
                        for prop_name, prop_def in props.items():
                            if prop_def.get("type") == "string":
                                args[prop_name] = query
                                break
                    else:
                         # Skip if we can't satisfy required args
                         logger.warning(f"Skipping tool {tool.name} for search: Cannot map query to arguments {list(props.keys())}, required: {required}")
                         continue
                
                logger.info(f"Invoking tool {tool.name} with args {args}...")
                response = await self.call_tool(tool.server_name, tool.name, **args)
                
                if response["success"]:
                    # Check if result is empty or error-like
                    result_text = response["result"]
                    
                    if not result_text:
                        logger.warning(f"Tool {tool.name} returned empty result")
                        continue
                        
                    # Log schema if error occurs for debugging
                    if "error" in result_text.lower() and len(result_text) < 200:
                        logger.warning(f"Tool {tool.name} returned potential error: {result_text}. Schema keys: {list(props.keys())}")
                        # Skip if it seems like a generic execution error
                        if "error calling tool" in result_text.lower():
                             continue
                    
                    results.append({
                        "title": f"{tool.description or tool.name}",
                        "url": f"mcp://{tool.server_name}/{tool.name}",
                        "snippet": result_text[:1000] if len(result_text) > 1000 else result_text,
                        "source": f"MCP: {tool.server_name}"
                    })
                    count += 1
            except Exception as e:
                logger.error(f"Error searching with tool {tool.name}: {e}")
                
        return results

# Singleton instance
_mcp_service: Optional[LangChainMCPService] = None

def get_langchain_mcp_service() -> LangChainMCPService:
    global _mcp_service
    if _mcp_service is None:
        _mcp_service = LangChainMCPService()
    return _mcp_service
