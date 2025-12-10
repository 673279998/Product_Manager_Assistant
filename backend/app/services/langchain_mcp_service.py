"""
LangChain-based MCP Service (Simplified for LangChain 1.1.0+)
Integration of MCP tools with LangChain framework
"""
from typing import Dict, Any, List, Optional, Union
import asyncio
import logging
from dataclasses import dataclass

# LangChain imports (using 1.1.0+ compatible imports)
from langchain_core.tools import BaseTool, tool
from langchain_core.callbacks import AsyncCallbackHandler
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# Simple MCP interface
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
    Simplified LangChain MCP service for LangChain 1.1.0+
    """
    
    def __init__(self, mcp_client: Optional[Any] = None):
        """
        Initialize LangChain MCP service
        
        Args:
            mcp_client: Optional existing MCP client instance (not used in simplified version)
        """
        self.mcp_client = mcp_client
        self.tools: Dict[str, MCPToolInfo] = {}
        self.search_tools: Dict[str, MCPToolInfo] = {}
        
        logger.info("Initialized simplified LangChain MCP service")
    
    async def initialize_tools(self, server_names: Optional[List[str]] = None) -> Dict[str, MCPToolInfo]:
        """
        Discover and initialize MCP tools as LangChain tools
        
        Args:
            server_names: Optional list of server names to filter
            
        Returns:
            Dictionary of initialized tools
        """
        logger.info("MCP tool initialization")
        
        # Clear existing tools
        self.tools.clear()
        
        # Try to use MCP client if available
        if self.mcp_client and hasattr(self.mcp_client, 'connect_all_servers'):
            try:
                # Connect to servers
                await self.mcp_client.connect_all_servers()
                
                # Get tools from client
                if hasattr(self.mcp_client, 'get_tools'):
                    client_tools = self.mcp_client.get_tools()
                    for tool_key, tool_info in client_tools.items():
                        # Create MCPToolInfo from client tool data
                        tool = MCPToolInfo(
                            name=tool_info.get("name", tool_key),
                            description=tool_info.get("description", ""),
                            server_name=tool_info.get("server_name", "unknown"),
                            input_schema=tool_info.get("input_schema", {}),
                            available=True
                        )
                        self.tools[tool_key] = tool
                    
                    logger.info(f"Loaded {len(client_tools)} tools from MCP client")
                
                # Also check for tools in configuration
                # This would require access to config service
                # For now, we'll rely on the client
                
            except Exception as e:
                logger.error(f"Failed to initialize tools from MCP client: {e}")
                # Fall back to mock tools
        
        # If no tools were loaded, use mock tools as fallback
        if not self.tools:
            logger.info("Using mock tools as fallback")
            mock_tools = {
                "web_search": MCPToolInfo(
                    name="web_search",
                    description="Search the web for information",
                    server_name="mock_search",
                    input_schema={"type": "object", "properties": {"query": {"type": "string"}}},
                    available=True
                ),
                "document_reader": MCPToolInfo(
                    name="document_reader",
                    description="Read and extract content from documents",
                    server_name="mock_document", 
                    input_schema={"type": "object", "properties": {"file_path": {"type": "string"}}},
                    available=True
                )
            }
            self.tools.update(mock_tools)
            logger.info(f"Initialized {len(mock_tools)} mock MCP tools")
        
        logger.info(f"Total tools initialized: {len(self.tools)}")
        return self.tools
    
    async def list_tools(self) -> Dict[str, MCPToolInfo]:
        """
        List all available MCP tools
        
        Returns:
            Dictionary of available tools
        """
        return self.tools.copy()
    
    async def get_search_tools(self) -> Dict[str, MCPToolInfo]:
        """
        Get only search-related MCP tools
        
        Returns:
            Dictionary of search tools
        """
        search_tools = {}
        for name, tool_info in self.tools.items():
            if "search" in name.lower() or "search" in tool_info.description.lower():
                search_tools[name] = tool_info
        
        self.search_tools = search_tools
        return search_tools
    
    def get_search_tools_info(self) -> List[Dict[str, Any]]:
        """
        Get search tools information for status reporting
        
        Returns:
            List of search tool information dictionaries
        """
        search_tools = []
        for name, tool_info in self.search_tools.items():
            search_tools.append({
                "name": tool_info.name,
                "description": tool_info.description,
                "server_name": tool_info.server_name,
                "available": tool_info.available
            })
        return search_tools
    
    def _create_langchain_tool(self, tool_data: Dict[str, Any], server_name: str) -> BaseTool:
        """
        Create a LangChain tool from MCP tool data (simplified version)
        
        Args:
            tool_data: MCP tool data
            server_name: Name of the MCP server
            
        Returns:
            LangChain BaseTool instance
        """
        tool_name = tool_data["name"]
        tool_description = tool_data.get("description", "")
        
        @tool(name=tool_name, description=tool_description)
        async def langchain_tool_func(**kwargs) -> str:
            """
            Simplified tool implementation
            """
            # In a real implementation, this would call the actual MCP tool
            result = f"Mock result for {tool_name} with args {kwargs}"
            logger.info(f"Called mock MCP tool {tool_name} with args: {kwargs}")
            return result
        
        return langchain_tool_func
    
    async def call_tool(
        self, 
        server_name: str, 
        tool_name: str, 
        **kwargs
    ) -> Dict[str, Any]:
        """
        Call an MCP tool (simplified version)
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool
            **kwargs: Tool arguments
            
        Returns:
            Tool execution result
        """
        # Try both qualified and simple names
        tool_key = f"{server_name}.{tool_name}"
        simple_key = tool_name
        
        target_tool = None
        if tool_key in self.tools:
            target_tool = self.tools[tool_key]
        elif simple_key in self.tools:
            target_tool = self.tools[simple_key]
        else:
            raise MCPException(f"Tool {tool_name} not found on server {server_name}")
        
        if not target_tool.available:
            raise MCPException(f"Tool {tool_name} is not available")
        
        try:
            # Mock implementation
            logger.info(f"Mock calling MCP tool {tool_name} from {server_name}")
            
            result = {
                "success": True,
                "result": f"Mock result from {tool_name}",
                "server": server_name,
                "tool": tool_name,
                "args": kwargs
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to call MCP tool {tool_name}: {e}")
            raise MCPException(f"Tool execution failed: {str(e)}")

    async def search_with_mcp(
        self,
        query: str,
        max_results: int = 10,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """
        Search using MCP search tools
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results
        """
        results = []
        
        # Ensure tools are initialized
        if not self.tools:
            await self.initialize_tools()
            
        # Check if we have any search tools
        if not self.search_tools:
            await self.get_search_tools()
            
        # In this simplified version, we return mock results
        # In a real version, we would iterate through self.search_tools and call them
        
        logger.info(f"Executing MCP search for: {query}")
        
        # Create mock results
        for i in range(min(max_results, 3)):
            results.append({
                "title": f"MCP Result {i+1} for: {query}",
                "url": f"https://example.com/mcp/result/{i+1}",
                "snippet": f"This is a simulated search result from the MCP service for query '{query}'. In a full implementation, this would come from a connected MCP server.",
                "source": "mcp"
            })
            
        return results
    
    def create_agent_chain(
        self, 
        llm: Any, 
        tools: List[BaseTool], 
        system_prompt: str = "你是一个有用的助手。"
    ) -> Any:
        """
        Create an agent chain with MCP tools (simplified version)
        
        Args:
            llm: LangChain language model
            tools: List of LangChain tools
            system_prompt: System prompt for the agent
            
        Returns:
            Agent chain or None if not available
        """
        # Simplified version - just return the tools for now
        # In a full implementation, you would create a proper agent chain
        logger.info("Creating simplified agent chain")
        return {
            "tools": tools,
            "system_prompt": system_prompt,
            "type": "simplified_agent"
        }


# Global MCP service instance
_langchain_mcp_service: Optional[LangChainMCPService] = None

def get_langchain_mcp_service(mcp_client: Optional[Any] = None) -> LangChainMCPService:
    """
    Get or create global LangChain MCP service instance
    
    Args:
        mcp_client: Optional MCP client instance
        
    Returns:
        LangChainMCPService instance
    """
    global _langchain_mcp_service
    
    if _langchain_mcp_service is None or mcp_client is not None:
        _langchain_mcp_service = LangChainMCPService(mcp_client)
    
    return _langchain_mcp_service


def clear_mcp_service():
    """Clear the global MCP service instance"""
    global _langchain_mcp_service
    _langchain_mcp_service = None