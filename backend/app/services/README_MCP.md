# MCP Client Service Documentation

## Overview

The MCP (Model Context Protocol) Client Service enables the application to connect to external MCP servers and invoke their tools. This is particularly useful for integrating search capabilities and other external services.

## Architecture

```
Our FastAPI Application (MCP Client)
    ↓ starts and connects via stdio
MCP Server Process (searxng-simple-mcp, brave-search, etc.)
    ↓ calls external services
External Services (SearXNG, Brave API, etc.)
```

## Installation

The MCP client requires the `mcp` Python package:

```bash
pip install mcp
```

This package is already listed in `requirements.txt`.

## Configuration

MCP servers are configured in the application's config file (`data/config.json`):

```json
{
  "mcpServers": {
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": ["--from", "iflow-mcp_searxng-simple-mcp", "searxng-simple-mcp"],
      "env": {},
      "values": {}
    },
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "your-encrypted-api-key"
      }
    },
    "exa-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-exa"],
      "env": {
        "EXA_API_KEY": "your-encrypted-api-key"
      }
    }
  }
}
```

### Configuration Fields

- **command**: The command to run the MCP server (`uvx` for Python packages, `npx` for Node.js packages)
- **args**: Command-line arguments to pass to the command
- **env**: Environment variables (API keys are automatically encrypted by ConfigService)
- **values**: Additional configuration values (optional)

### System Requirements

To run MCP servers, you need:

- **For Python MCP servers**: `uv` and `uvx` installed
  - Install: `pip install uv` or see https://docs.astral.sh/uv/
- **For Node.js MCP servers**: `npx` (comes with Node.js)

## Usage

### Basic Usage

```python
from app.services import get_mcp_client, MCPException

# Get MCP client with configuration
mcp_servers_config = config_service.get_mcp_servers()
mcp_client = get_mcp_client(mcp_servers_config)

if mcp_client is None:
    # MCP not available
    return

# Connect to a server
try:
    await mcp_client.connect_server("searxng-simple-mcp")
except MCPException as e:
    print(f"Connection failed: {e}")

# Call a tool
result = await mcp_client.call_tool(
    server_name="searxng-simple-mcp",
    tool_name="search",
    arguments={"query": "healthy snacks trends 2025"}
)

# List available tools
tools = await mcp_client.list_tools("searxng-simple-mcp")
for tool in tools:
    print(f"Tool: {tool['name']} - {tool['description']}")
```

### Using Context Manager

```python
# Managed connection (automatically handles connection)
async with mcp_client.managed_connection("brave-search") as session:
    result = await session.call_tool("brave_web_search", {
        "query": "food industry trends"
    })
```

### Listing Search Tools

```python
# List all search-related tools across all servers
search_tools = await mcp_client.list_search_tools_async()

for tool in search_tools:
    print(f"Server: {tool['server']}")
    print(f"Tool: {tool['name']}")
    print(f"Description: {tool['description']}")
    print(f"Full name: {tool['full_name']}")
```

### Checking Server Status

```python
# Check if a server is connected
if mcp_client.is_server_connected("searxng-simple-mcp"):
    print("Server is connected")

# Get status of a specific server
status = mcp_client.get_server_status("brave-search")
# Returns: "connected", "disconnected", "failed", "timeout", or "unknown"

# Get status of all servers
all_status = mcp_client.get_all_server_status()
```

### Connecting to All Servers

```python
# Connect to all configured servers at startup
await mcp_client.connect_all_servers()
```

## Error Handling

The MCP client includes comprehensive error handling:

### Connection Errors

- **Timeout**: If a server doesn't respond within 30 seconds
- **Retry Logic**: Automatically retries connection up to 3 times with exponential backoff
- **Status Tracking**: Tracks connection status for each server

```python
try:
    await mcp_client.connect_server("my-server")
except MCPException as e:
    if "timeout" in str(e):
        print("Server connection timed out")
    elif "Failed to connect" in str(e):
        print("Server connection failed")
```

### Tool Call Errors

```python
try:
    result = await mcp_client.call_tool(
        server_name="searxng-simple-mcp",
        tool_name="search",
        arguments={"query": "test"}
    )
except MCPException as e:
    print(f"Tool call failed: {e}")
```

## Features

### 1. Connection Management

- **Automatic Reconnection**: Detects dead connections and reconnects automatically
- **Connection Pooling**: Reuses existing connections when possible
- **Timeout Control**: Configurable connection timeout (default: 30 seconds)
- **Retry Mechanism**: Retries failed connections with exponential backoff

### 2. Server Status Tracking

- Tracks connection status for each server
- Provides status queries for monitoring
- Logs all connection events

### 3. Tool Discovery

- Lists all available tools from any server
- Identifies search-related tools automatically
- Provides tool schemas for validation

### 4. Async/Await Support

- Fully asynchronous implementation
- Non-blocking I/O operations
- Compatible with FastAPI async routes

## Integration with Search Service

The MCP client is designed to integrate with the SearchService:

```python
class SearchService:
    def __init__(self, config):
        self.mcp_client = get_mcp_client(config.get("mcpServers", {}))
    
    async def search_via_mcp(self, query: str, server_name: str = None):
        if not self.mcp_client:
            raise Exception("MCP not available")
        
        # Auto-select a search tool if server not specified
        if server_name is None:
            search_tools = await self.mcp_client.list_search_tools_async()
            if not search_tools:
                raise Exception("No MCP search tools available")
            server_name = search_tools[0]["server"]
            tool_name = search_tools[0]["name"]
        
        # Call the search tool
        result = await self.mcp_client.call_tool(
            server_name=server_name,
            tool_name=tool_name,
            arguments={"query": query}
        )
        
        return result
```

## Logging

The MCP client uses Python's logging module:

```python
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app.services.mcp_client")
```

Log levels:
- **INFO**: Connection events, tool calls
- **WARNING**: Reconnection attempts, dead sessions
- **ERROR**: Connection failures, tool call errors

## Troubleshooting

### MCP Package Not Installed

```
MCPException: MCP package not installed. Install with: pip install mcp
```

**Solution**: Install the mcp package:
```bash
pip install mcp
```

### Connection Timeout

```
MCPException: Connection timeout for MCP server 'server-name' after 3 attempts
```

**Possible causes**:
- Server command is incorrect
- Required package manager (uvx/npx) not installed
- Network issues
- Server package not available

**Solution**:
1. Verify the command and args in configuration
2. Ensure uvx or npx is installed
3. Test the command manually in terminal

### Server Not Found

```
MCPException: MCP server 'server-name' not configured
```

**Solution**: Add the server to your configuration file.

### Tool Call Failed

```
MCPException: Tool call failed for 'tool-name' on 'server-name'
```

**Possible causes**:
- Tool name is incorrect
- Invalid arguments
- Server is not responding

**Solution**:
1. List available tools: `await mcp_client.list_tools(server_name)`
2. Check tool schema for correct arguments
3. Verify server is connected: `mcp_client.is_server_connected(server_name)`

## Best Practices

1. **Initialize Once**: Create a single global MCP client instance
2. **Connect at Startup**: Connect to all servers during application startup
3. **Handle Errors**: Always wrap MCP calls in try-except blocks
4. **Check Availability**: Check if MCP is available before using
5. **Monitor Status**: Regularly check server connection status
6. **Use Context Managers**: Use `managed_connection()` for one-off operations
7. **Log Events**: Enable logging to track connection issues

## Example: Complete Integration

```python
from fastapi import FastAPI, HTTPException
from app.services import get_config_service, get_mcp_client, MCPException

app = FastAPI()

# Initialize at startup
@app.on_event("startup")
async def startup_event():
    config_service = get_config_service()
    mcp_config = config_service.get_mcp_servers()
    
    if mcp_config:
        mcp_client = get_mcp_client(mcp_config)
        if mcp_client:
            await mcp_client.connect_all_servers()
            print("MCP servers connected")

# API endpoint
@app.post("/api/mcp/search")
async def mcp_search(query: str, server: str = None):
    mcp_client = get_mcp_client()
    
    if not mcp_client:
        raise HTTPException(status_code=503, detail="MCP not available")
    
    try:
        # Auto-select server if not specified
        if server is None:
            search_tools = await mcp_client.list_search_tools_async()
            if not search_tools:
                raise HTTPException(status_code=404, detail="No search tools available")
            server = search_tools[0]["server"]
            tool_name = search_tools[0]["name"]
        else:
            # Use specified server
            tools = await mcp_client.list_tools(server)
            search_tool = next((t for t in tools if "search" in t["name"].lower()), None)
            if not search_tool:
                raise HTTPException(status_code=404, detail=f"No search tool on server {server}")
            tool_name = search_tool["name"]
        
        # Call the tool
        result = await mcp_client.call_tool(
            server_name=server,
            tool_name=tool_name,
            arguments={"query": query}
        )
        
        return {"result": result}
        
    except MCPException as e:
        raise HTTPException(status_code=500, detail=str(e))

# Cleanup at shutdown
@app.on_event("shutdown")
async def shutdown_event():
    mcp_client = get_mcp_client()
    if mcp_client:
        await mcp_client.disconnect_all_servers()
        print("MCP servers disconnected")
```

## References

- [Model Context Protocol Documentation](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Available MCP Servers](https://github.com/modelcontextprotocol/servers)
