# Search Service Documentation

## Overview

The `SearchService` provides a unified interface for executing web searches across multiple search providers. It supports traditional search APIs (SerpAPI, Tavily) and MCP (Model Context Protocol) search tools.

## Features

- **Multiple Provider Support**: SerpAPI, Tavily, and MCP search tools
- **Auto-Selection**: Automatically chooses the best available provider
- **Fallback Mechanism**: Falls back to alternative providers on failure
- **Unified Results**: Standardized `SearchResult` format across all providers
- **LLM-Ready Formatting**: Format results for LLM consumption

## Installation

### Required Dependencies

```bash
pip install mcp  # For MCP support (required)
```

### Optional Dependencies

```bash
pip install google-search-results  # For SerpAPI support
pip install tavily-python          # For Tavily support
```

## Usage

### Basic Usage

```python
from app.services import SearchService, get_search_service
from app.services import MCPClient

# Initialize with MCP client
mcp_client = MCPClient(mcp_servers_config)
await mcp_client.connect_all_servers()

search_service = SearchService(mcp_client=mcp_client)

# Execute search (auto-selects best provider)
results = await search_service.search("健康零食趋势 2025")

# Print results
for result in results:
    print(f"Title: {result.title}")
    print(f"URL: {result.url}")
    print(f"Snippet: {result.snippet}")
    print(f"Source: {result.source}")
    print("-" * 40)
```

### Using Specific Provider

```python
# Use MCP search
results = await search_service.search(
    "健康零食趋势",
    provider="mcp",
    num_results=5
)

# Use SerpAPI (if configured)
results = await search_service.search(
    "健康零食趋势",
    provider="serpapi",
    num_results=10
)

# Use Tavily (if configured)
results = await search_service.search(
    "健康零食趋势",
    provider="tavily",
    num_results=10
)
```

### Using Specific MCP Tool

```python
# Specify exact MCP server and tool
results = await search_service.search(
    "健康零食趋势",
    provider="mcp",
    server_name="searxng-simple-mcp",
    tool_name="search",
    num_results=5
)
```

### Format Results for LLM

```python
# Get search results
results = await search_service.search("健康零食趋势")

# Format for LLM prompt
formatted_text = search_service.format_results_for_llm(
    results,
    max_length=4000
)

# Use in LLM prompt
prompt = f"""
Based on the following search results, analyze the trends:

{formatted_text}

Please provide a summary of key trends...
"""
```

### List Available Providers

```python
# List all available providers
providers = search_service.list_available_providers()
print(f"Available providers: {providers}")

# Get provider status
status = search_service.get_provider_status()
print(f"Provider status: {status}")

# List MCP search tools
mcp_tools = await search_service.list_mcp_search_tools()
for tool in mcp_tools:
    print(f"Server: {tool['server']}")
    print(f"Tool: {tool['name']}")
    print(f"Description: {tool['description']}")
```

## Configuration

### Initialize with All Providers

```python
from app.services import SearchService, MCPClient

# Initialize MCP client
mcp_client = MCPClient({
    "searxng-simple-mcp": {
        "command": "uvx",
        "args": ["--from", "iflow-mcp_searxng-simple-mcp", "searxng-simple-mcp"],
        "env": {}
    },
    "brave-search": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-brave-search"],
        "env": {
            "BRAVE_API_KEY": "your-api-key"
        }
    }
})

# Initialize search service with all providers
search_service = SearchService(
    serpapi_key="your-serpapi-key",
    tavily_key="your-tavily-key",
    mcp_client=mcp_client
)
```

### Using Global Instance

```python
from app.services import get_search_service, get_mcp_client

# Get MCP client
mcp_client = get_mcp_client(mcp_servers_config)

# Get or create global search service
search_service = get_search_service(
    mcp_client=mcp_client
)

# Use the service
results = await search_service.search("query")
```

## MCP Search Integration

### How MCP Search Works

1. **Tool Discovery**: Lists all available MCP search tools from connected servers
2. **Tool Selection**: Auto-selects appropriate tool or uses specified tool
3. **Parameter Mapping**: Maps query and num_results to tool-specific parameters
4. **Result Parsing**: Parses various MCP result formats into unified `SearchResult`

### Supported MCP Search Tools

The service automatically detects search tools by looking for keywords in tool names and descriptions:
- Tools with "search" in name or description
- Tools with "query" in name or description

### Parameter Mapping

Different MCP tools use different parameter names. The service automatically maps:

**Query Parameters:**
- `query`, `q`, `search_query`, `text`, `search`

**Limit Parameters:**
- `num_results`, `limit`, `max_results`, `count`, `n`

### Result Format Handling

The service handles multiple MCP result formats:

1. **MCP Standard Response** (with `content` attribute)
2. **Dictionary with results key** (`results`, `items`, `data`)
3. **Direct list of results**
4. **JSON text content**

Each result is parsed to extract:
- **Title**: `title`, `name`, `heading`
- **URL**: `url`, `link`, `href`
- **Snippet**: `snippet`, `description`, `content`, `text`, `summary`

## SearchResult Class

```python
@dataclass
class SearchResult:
    title: str       # Result title
    url: str         # Result URL
    snippet: str     # Result snippet/description
    source: str      # Provider source (e.g., "mcp:searxng-simple-mcp")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "source": self.source
        }
```

## Error Handling

```python
from app.services import SearchAPIException

try:
    results = await search_service.search("query")
except SearchAPIException as e:
    print(f"Search failed: {e}")
    # Handle error (e.g., try different provider, show error to user)
```

### Common Errors

- `SearchAPIException("No search providers configured")` - No providers available
- `SearchAPIException("Search query cannot be empty")` - Empty query
- `SearchAPIException("MCP client not configured")` - MCP not initialized
- `SearchAPIException("All search providers failed")` - All fallbacks failed

## Provider Priority

When using `provider="auto"`, the service selects providers in this order:

1. **MCP** - Most flexible, supports multiple tools
2. **Tavily** - Good for general web search
3. **SerpAPI** - Google search results

## Best Practices

### 1. Use MCP as Primary Provider

MCP provides the most flexibility and doesn't require API keys for some tools (like searxng-simple-mcp).

```python
# Prefer MCP
search_service = SearchService(mcp_client=mcp_client)
results = await search_service.search("query")  # Auto-uses MCP
```

### 2. Configure Fallbacks

Configure multiple providers for reliability:

```python
search_service = SearchService(
    mcp_client=mcp_client,
    tavily_key=tavily_key  # Fallback if MCP fails
)
```

### 3. Limit Result Count

Request only the number of results you need:

```python
# Get 5 results instead of default 10
results = await search_service.search("query", num_results=5)
```

### 4. Format for LLM

Always format results before sending to LLM:

```python
results = await search_service.search("query")
formatted = search_service.format_results_for_llm(results, max_length=4000)
```

### 5. Handle Errors Gracefully

```python
try:
    results = await search_service.search("query")
except SearchAPIException as e:
    logger.error(f"Search failed: {e}")
    # Provide fallback or error message to user
    results = []
```

## Integration with LLM Service

```python
from app.services import SearchService, LLMService

# Execute search
search_results = await search_service.search("健康零食趋势 2025")

# Format for LLM
formatted_results = search_service.format_results_for_llm(search_results)

# Create prompt
prompt = f"""
Based on the following search results about healthy snack trends in 2025:

{formatted_results}

Please analyze:
1. Key trends
2. Market opportunities
3. Consumer preferences
"""

# Generate analysis
analysis = await llm_service.generate(
    prompt=prompt,
    provider_name="openai",
    system_prompt="You are a food industry analyst."
)
```

## Testing

### Test MCP Search

```python
# Test MCP connection and search
mcp_client = MCPClient(mcp_config)
await mcp_client.connect_all_servers()

search_service = SearchService(mcp_client=mcp_client)

# List available tools
tools = await search_service.list_mcp_search_tools()
print(f"Available MCP search tools: {tools}")

# Test search
results = await search_service.search("test query", provider="mcp")
print(f"Found {len(results)} results")
```

### Test Provider Fallback

```python
# Test with intentionally failing provider
search_service = SearchService(
    mcp_client=None,  # MCP not available
    tavily_key="invalid-key"  # Will fail
)

try:
    results = await search_service.search("query")
except SearchAPIException as e:
    print(f"Expected failure: {e}")
```

## Performance Considerations

- **MCP Startup**: First MCP tool call may be slow (server startup)
- **Connection Reuse**: MCP connections are reused across calls
- **Result Caching**: Consider implementing caching for repeated queries
- **Timeout Handling**: MCP calls have 30-second timeout by default

## Troubleshooting

### MCP Search Not Working

1. Check MCP client is initialized:
   ```python
   if not search_service.mcp_client:
       print("MCP client not configured")
   ```

2. Verify MCP servers are connected:
   ```python
   status = mcp_client.get_all_server_status()
   print(f"Server status: {status}")
   ```

3. List available tools:
   ```python
   tools = await search_service.list_mcp_search_tools()
   print(f"Available tools: {tools}")
   ```

### No Results Returned

1. Check if query is valid
2. Verify provider is available
3. Check provider-specific logs
4. Try different provider

### Result Parsing Issues

If MCP results aren't parsing correctly:

1. Check the raw result format:
   ```python
   result = await mcp_client.call_tool(server, tool, args)
   print(f"Raw result: {result}")
   ```

2. Update `_parse_mcp_results` method to handle new format

## Future Enhancements

- [ ] Result caching
- [ ] Parallel multi-provider search
- [ ] Result deduplication
- [ ] Advanced filtering options
- [ ] Search result ranking
- [ ] More provider integrations
