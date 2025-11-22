"""
MCP (Model Context Protocol) Client Service
Manages connections to MCP servers and tool invocations
"""
from typing import Dict, Any, List, Optional
import asyncio
import logging
from contextlib import asynccontextmanager

try:
    from mcp import ClientSession, StdioServerParameters
    try:
        from mcp.client.stdio import stdio_client
    except ImportError:
        # Try alternative import paths
        try:
            from mcp.client import stdio_client
        except ImportError:
            # If still fails, set to None to indicate import failure
            stdio_client = None
            raise
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    ClientSession = None
    StdioServerParameters = None
    stdio_client = None


logger = logging.getLogger(__name__)


class MCPException(Exception):
    """Exception raised for MCP-related errors"""
    pass


class MCPClient:
    """
    MCP Client for managing connections to MCP servers
    
    This client acts as an MCP client to connect to external MCP servers
    (like searxng-simple-mcp, brave-search, etc.) and call their tools.
    """
    
    def __init__(self, mcp_servers_config: Dict[str, Any]):
        """
        Initialize MCP client with server configurations
        
        Args:
            mcp_servers_config: Dictionary of MCP server configurations
                {
                    "server-name": {
                        "command": "uvx" | "npx",
                        "args": ["--from", "package", "command"],
                        "env": {"KEY": "value"},
                        "values": {}
                    }
                }
        
        Raises:
            MCPException: If MCP package is not installed
        """
        if not MCP_AVAILABLE:
            raise MCPException(
                "MCP package not installed. Install with: pip install mcp"
            )
        
        self.servers_config = mcp_servers_config
        self.sessions: Dict[str, ClientSession] = {}
        self.server_status: Dict[str, str] = {}
        self._connection_timeout = 30  # seconds
        self._reconnect_attempts = 3
        
        logger.info(f"Initialized MCP client with {len(mcp_servers_config)} server(s)")
    
    async def connect_all_servers(self):
        """Connect to all configured MCP servers"""
        for server_name in self.servers_config.keys():
            try:
                await self.connect_server(server_name)
            except Exception as e:
                logger.error(f"Failed to connect to MCP server '{server_name}': {e}")
                self.server_status[server_name] = "failed"
    
    async def connect_server(self, server_name: str) -> ClientSession:
        """
        Connect to a specific MCP server
        
        Args:
            server_name: Name of the server to connect
            
        Returns:
            ClientSession instance
            
        Raises:
            MCPException: If connection fails
        """
        if server_name not in self.servers_config:
            raise MCPException(f"MCP server '{server_name}' not configured")
        
        # Check if already connected
        if server_name in self.sessions:
            session = self.sessions[server_name]
            # Verify session is still active
            try:
                # Try to list tools to verify connection
                await asyncio.wait_for(
                    session.list_tools(),
                    timeout=5
                )
                logger.info(f"MCP server '{server_name}' already connected")
                return session
            except Exception:
                # Session is dead, reconnect
                logger.warning(f"MCP server '{server_name}' session dead, reconnecting")
                await self.disconnect_server(server_name)
        
        config = self.servers_config[server_name]
        
        # Attempt connection with retries
        for attempt in range(self._reconnect_attempts):
            try:
                session = await self._connect_server(server_name, config)
                self.sessions[server_name] = session
                self.server_status[server_name] = "connected"
                logger.info(f"Successfully connected to MCP server '{server_name}'")
                return session
            except asyncio.TimeoutError:
                logger.warning(
                    f"Connection timeout for MCP server '{server_name}' "
                    f"(attempt {attempt + 1}/{self._reconnect_attempts})"
                )
                if attempt == self._reconnect_attempts - 1:
                    self.server_status[server_name] = "timeout"
                    raise MCPException(
                        f"Connection timeout for MCP server '{server_name}' "
                        f"after {self._reconnect_attempts} attempts"
                    )
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
            except Exception as e:
                logger.error(
                    f"Failed to connect to MCP server '{server_name}' "
                    f"(attempt {attempt + 1}/{self._reconnect_attempts}): {e}"
                )
                if attempt == self._reconnect_attempts - 1:
                    self.server_status[server_name] = "error"
                    raise MCPException(
                        f"Failed to connect to MCP server '{server_name}': {str(e)}"
                    )
                await asyncio.sleep(2 ** attempt)
    
    async def _connect_server(
        self,
        server_name: str,
        config: Dict[str, Any]
    ) -> ClientSession:
        """
        Internal method to establish connection to MCP server
        
        Args:
            server_name: Name of the server
            config: Server configuration
            
        Returns:
            Initialized ClientSession
            
        Raises:
            MCPException: If connection fails
        """
        try:
            # Create server parameters with proper environment
            env = config.get("env", {}).copy()
            # Ensure UTF-8 encoding for subprocess output
            env["PYTHONIOENCODING"] = "utf-8"
            
            server_params = StdioServerParameters(
                command=config["command"],
                args=config.get("args", []),
                env=env
            )
            
            logger.info(
                f"Starting MCP server '{server_name}' with command: "
                f"{config['command']} {' '.join(config.get('args', []))}"
            )
            
            # Check if stdio_client is available
            if stdio_client is None:
                raise MCPException("stdio_client not available. Please check MCP package installation.")
            
            # Use stdio_client as async context manager properly
            # Store the context manager to keep it alive
            stdio_context = stdio_client(server_params)
            
            try:
                # Enter the context manager
                read_stream, write_stream = await stdio_context.__aenter__()
                
                # Create session
                session = ClientSession(read_stream, write_stream)
                
                # Store context manager reference in session for cleanup
                session._stdio_context = stdio_context
                
                # Initialize session with timeout
                await asyncio.wait_for(
                    session.initialize(),
                    timeout=self._connection_timeout
                )
                
                logger.info(f"MCP server '{server_name}' initialized successfully")
                
                return session
                
            except Exception as e:
                # Clean up context manager on error
                try:
                    await stdio_context.__aexit__(type(e), e, e.__traceback__)
                except Exception as cleanup_error:
                    logger.warning(f"Error during cleanup: {cleanup_error}")
                raise
            
        except asyncio.TimeoutError:
            raise
        except Exception as e:
            raise MCPException(
                f"Failed to connect to MCP server '{server_name}': {str(e)}"
            )
    
    async def disconnect_server(self, server_name: str):
        """
        Disconnect from a specific MCP server
        
        Args:
            server_name: Name of the server to disconnect
        """
        if server_name in self.sessions:
            try:
                session = self.sessions[server_name]
                
                # Clean up stdio context if it exists
                if hasattr(session, '_stdio_context'):
                    try:
                        await session._stdio_context.__aexit__(None, None, None)
                    except Exception as ctx_error:
                        logger.warning(f"Error closing stdio context: {ctx_error}")
                
                # Remove session
                del self.sessions[server_name]
                self.server_status[server_name] = "disconnected"
                logger.info(f"Disconnected from MCP server '{server_name}'")
            except Exception as e:
                logger.error(f"Error disconnecting from MCP server '{server_name}': {e}")
    
    async def disconnect_all_servers(self):
        """Disconnect from all MCP servers"""
        server_names = list(self.sessions.keys())
        for server_name in server_names:
            await self.disconnect_server(server_name)
    
    async def call_tool(
        self,
        server_name: str,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> Any:
        """
        Call a tool on an MCP server
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool to call
            arguments: Tool arguments
            
        Returns:
            Tool execution result
            
        Raises:
            MCPException: If tool call fails
        """
        try:
            # Ensure server is connected
            session = await self.connect_server(server_name)
            
            logger.info(
                f"Calling tool '{tool_name}' on MCP server '{server_name}' "
                f"with arguments: {arguments}"
            )
            
            # Call the tool
            result = await session.call_tool(tool_name, arguments)
            
            logger.info(f"Tool '{tool_name}' executed successfully")
            
            return result
            
        except Exception as e:
            logger.error(
                f"Failed to call tool '{tool_name}' on MCP server '{server_name}': {e}"
            )
            raise MCPException(
                f"Tool call failed for '{tool_name}' on '{server_name}': {str(e)}"
            )
    
    async def list_tools(self, server_name: str) -> List[Dict[str, Any]]:
        """
        List all tools available on a specific MCP server
        
        Args:
            server_name: Name of the MCP server
            
        Returns:
            List of tool information dictionaries
            
        Raises:
            MCPException: If listing fails
        """
        try:
            # Ensure server is connected
            session = await self.connect_server(server_name)
            
            # List tools
            tools_response = await session.list_tools()
            
            # Convert to dictionary format
            tools = []
            for tool in tools_response.tools:
                tools.append({
                    "name": tool.name,
                    "description": tool.description,
                    "inputSchema": tool.inputSchema
                })
            
            logger.info(f"Listed {len(tools)} tool(s) from MCP server '{server_name}'")
            
            return tools
            
        except Exception as e:
            logger.error(f"Failed to list tools from MCP server '{server_name}': {e}")
            raise MCPException(
                f"Failed to list tools from '{server_name}': {str(e)}"
            )
    
    async def list_all_tools(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        List all tools from all configured MCP servers
        
        Returns:
            Dictionary mapping server names to their tool lists
        """
        all_tools = {}
        
        # Process servers concurrently with individual timeouts
        async def get_server_tools(server_name: str):
            try:
                tools = await asyncio.wait_for(
                    self.list_tools(server_name),
                    timeout=30  # 30 seconds per server
                )
                return server_name, tools
            except asyncio.TimeoutError:
                logger.warning(f"Timeout listing tools from '{server_name}'")
                return server_name, []
            except Exception as e:
                logger.error(f"Failed to list tools from '{server_name}': {e}")
                return server_name, []
        
        # Gather results from all servers
        tasks = [get_server_tools(name) for name in self.servers_config.keys()]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Exception in list_all_tools: {result}")
                continue
            server_name, tools = result
            all_tools[server_name] = tools
        
        return all_tools
    
    def list_search_tools(self) -> List[Dict[str, str]]:
        """
        List all search-related tools from all MCP servers
        
        Returns:
            List of search tool information
        """
        search_tools = []
        
        # This is a synchronous wrapper that should be called after
        # list_all_tools has been called at least once
        for server_name in self.servers_config.keys():
            if server_name not in self.sessions:
                continue
            
            try:
                # Get cached tools from session
                # Note: This requires the session to have been initialized
                # In practice, you'd want to call list_all_tools first
                pass
            except Exception as e:
                logger.error(f"Error listing search tools from '{server_name}': {e}")
        
        return search_tools
    
    async def list_search_tools_async(self) -> List[Dict[str, str]]:
        """
        Asynchronously list all search-related tools from all MCP servers
        
        Returns:
            List of search tool information with server context
        """
        search_tools = []
        all_tools = await self.list_all_tools()
        
        for server_name, tools in all_tools.items():
            for tool in tools:
                tool_name = tool.get("name", "").lower()
                tool_desc = tool.get("description", "").lower()
                
                # Identify search-related tools
                if "search" in tool_name or "query" in tool_name or \
                   "search" in tool_desc or "query" in tool_desc:
                    search_tools.append({
                        "server": server_name,
                        "name": tool["name"],
                        "description": tool.get("description", ""),
                        "full_name": f"mcp:{server_name}:{tool['name']}",
                        "inputSchema": tool.get("inputSchema", {})
                    })
        
        logger.info(f"Found {len(search_tools)} search tool(s) across all MCP servers")
        
        return search_tools
    
    def get_server_status(self, server_name: str) -> str:
        """
        Get the connection status of a specific server
        
        Args:
            server_name: Name of the server
            
        Returns:
            Status string: "connected", "disconnected", "failed", "timeout", "unknown"
        """
        return self.server_status.get(server_name, "unknown")
    
    def get_all_server_status(self) -> Dict[str, str]:
        """
        Get connection status of all servers
        
        Returns:
            Dictionary mapping server names to their status
        """
        status = {}
        for server_name in self.servers_config.keys():
            status[server_name] = self.get_server_status(server_name)
        return status
    
    def is_server_connected(self, server_name: str) -> bool:
        """
        Check if a server is currently connected
        
        Args:
            server_name: Name of the server
            
        Returns:
            True if connected, False otherwise
        """
        return (
            server_name in self.sessions and
            self.server_status.get(server_name) == "connected"
        )
    
    @asynccontextmanager
    async def managed_connection(self, server_name: str):
        """
        Context manager for managed MCP server connection
        
        Usage:
            async with mcp_client.managed_connection("server-name") as session:
                result = await session.call_tool("tool-name", {})
        
        Args:
            server_name: Name of the server to connect
            
        Yields:
            ClientSession instance
        """
        session = None
        try:
            session = await self.connect_server(server_name)
            yield session
        except Exception as e:
            logger.error(f"Error in managed connection for {server_name}: {e}")
            raise MCPException(f"Error in managed connection for {server_name}: {str(e)}")
        finally:
            # Disconnect when exiting context manager
            if session:
                try:
                    await self.disconnect_server(server_name)
                except Exception as e:
                    logger.warning(f"Error disconnecting from {server_name}: {e}")


# Global MCP client instance
_mcp_client: Optional[MCPClient] = None


def get_mcp_client(mcp_servers_config: Optional[Dict[str, Any]] = None) -> Optional[MCPClient]:
    """
    Get or create global MCP client instance
    
    Args:
        mcp_servers_config: Optional MCP servers configuration.
                           If provided, will reinitialize the client.
    
    Returns:
        MCPClient instance or None if MCP is not available
    """
    global _mcp_client
    
    if not MCP_AVAILABLE:
        logger.warning("MCP package not available")
        return None
    
    if mcp_servers_config is not None:
        # Reinitialize with new config
        if mcp_servers_config:
            _mcp_client = MCPClient(mcp_servers_config)
        else:
            _mcp_client = None
    elif _mcp_client is None and mcp_servers_config is None:
        # No config provided and no existing client
        logger.warning("MCP client not initialized. Provide server config or call get_mcp_client(mcp_servers_config).")
        return None
    
    return _mcp_client
