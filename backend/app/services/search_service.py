"""
Search Service for managing multiple search providers
Supports SerpAPI, Tavily, and MCP search tools
"""
from typing import List, Dict, Any, Optional
import logging
from dataclasses import dataclass
from .mcp_client import MCPClient, MCPException


logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Structured search result"""
    title: str
    url: str
    snippet: str
    source: str = "unknown"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "source": self.source
        }


class SearchAPIException(Exception):
    """Exception raised for search API errors"""
    pass


class SearchService:
    """
    Service for managing and calling multiple search providers
    
    Supports:
    - SerpAPI (optional)
    - Tavily API (optional)
    - MCP search tools (primary)
    """
    
    def __init__(
        self,
        serpapi_key: Optional[str] = None,
        tavily_key: Optional[str] = None,
        mcp_client: Optional[MCPClient] = None
    ):
        """
        Initialize search service
        
        Args:
            serpapi_key: Optional SerpAPI key
            tavily_key: Optional Tavily API key
            mcp_client: Optional MCP client instance
        """
        self.serpapi_key = serpapi_key
        self.tavily_key = tavily_key
        self.mcp_client = mcp_client
        
        # Initialize available providers
        self.available_providers = self._detect_available_providers()
        
        logger.info(
            f"Initialized SearchService with providers: {self.available_providers}"
        )
    
    def _detect_available_providers(self) -> List[str]:
        """Detect which search providers are available"""
        providers = []
        
        if self.serpapi_key:
            providers.append("serpapi")
        
        if self.tavily_key:
            providers.append("tavily")
        
        if self.mcp_client:
            providers.append("mcp")
        
        return providers
    
    async def search(
        self,
        query: str,
        provider: str = "auto",
        num_results: int = 10,
        **kwargs
    ) -> List[SearchResult]:
        """
        Execute web search using specified or auto-selected provider
        
        Args:
            query: Search query string
            provider: Provider to use ("auto", "mcp", "serpapi", "tavily")
            num_results: Maximum number of results to return
            **kwargs: Additional provider-specific parameters
            
        Returns:
            List of SearchResult objects
            
        Raises:
            SearchAPIException: If search fails
        """
        if not query or not query.strip():
            raise SearchAPIException("Search query cannot be empty")
        
        # Auto-select provider if requested
        if provider == "auto":
            provider = self._auto_select_provider()
        
        logger.info(
            f"Executing search with provider '{provider}' for query: {query}"
        )
        
        try:
            if provider == "mcp":
                return await self._search_via_mcp(query, num_results, **kwargs)
            elif provider == "serpapi":
                return await self._search_via_serpapi(query, num_results, **kwargs)
            elif provider == "tavily":
                return await self._search_via_tavily(query, num_results, **kwargs)
            else:
                raise SearchAPIException(f"Unknown search provider: {provider}")
        
        except Exception as e:
            logger.error(f"Search failed with provider '{provider}': {e}")
            
            # Try fallback to another provider if auto mode
            if provider == "auto" or len(self.available_providers) > 1:
                logger.info("Attempting fallback to alternative provider")
                return await self._fallback_search(query, num_results, provider, **kwargs)
            
            raise SearchAPIException(f"Search failed: {str(e)}")
    
    def _auto_select_provider(self) -> str:
        """
        Automatically select the best available search provider
        
        Priority: MCP > Tavily > SerpAPI
        
        Returns:
            Provider name
            
        Raises:
            SearchAPIException: If no providers available
        """
        if not self.available_providers:
            raise SearchAPIException("No search providers configured")
        
        # Prefer MCP as it's the most flexible
        if "mcp" in self.available_providers:
            return "mcp"
        elif "tavily" in self.available_providers:
            return "tavily"
        elif "serpapi" in self.available_providers:
            return "serpapi"
        
        return self.available_providers[0]
    
    async def _fallback_search(
        self,
        query: str,
        num_results: int,
        failed_provider: str,
        **kwargs
    ) -> List[SearchResult]:
        """
        Attempt search with fallback providers
        
        Args:
            query: Search query
            num_results: Number of results
            failed_provider: Provider that failed
            **kwargs: Additional parameters
            
        Returns:
            List of SearchResult objects
            
        Raises:
            SearchAPIException: If all providers fail
        """
        # Try remaining providers
        for provider in self.available_providers:
            if provider == failed_provider:
                continue
            
            try:
                logger.info(f"Trying fallback provider: {provider}")
                
                if provider == "mcp":
                    return await self._search_via_mcp(query, num_results, **kwargs)
                elif provider == "serpapi":
                    return await self._search_via_serpapi(query, num_results, **kwargs)
                elif provider == "tavily":
                    return await self._search_via_tavily(query, num_results, **kwargs)
            
            except Exception as e:
                logger.warning(f"Fallback provider '{provider}' also failed: {e}")
                continue
        
        raise SearchAPIException("All search providers failed")

    async def _search_via_mcp(
        self,
        query: str,
        num_results: int,
        **kwargs
    ) -> List[SearchResult]:
        """
        Execute search via MCP search tools
        
        This method:
        1. Lists available MCP search tools
        2. Selects the best tool based on availability and user preference
        3. Calls the tool with appropriate parameters
        4. Parses results into unified format
        
        Args:
            query: Search query
            num_results: Maximum number of results
            **kwargs: Additional parameters:
                - server_name: Specific server to use
                - tool_name: Specific tool to use
                - mcp_servers: List of server names to filter (only use tools from these servers)
            
        Returns:
            List of SearchResult objects
            
        Raises:
            SearchAPIException: If MCP search fails
        """
        if not self.mcp_client:
            raise SearchAPIException("MCP client not configured")
        
        try:
            # Get available search tools
            search_tools = await self.mcp_client.list_search_tools_async()
            
            if not search_tools:
                # Try connecting to MCP servers first
                await self.mcp_client.connect_all_servers()
                # Check again after connecting
                search_tools = await self.mcp_client.list_search_tools_async()
                
                # If still no tools available, suggest installing SearXNG MCP
                if not search_tools:
                    raise SearchAPIException(
                        "No MCP search tools available. "
                        "Please install and configure the SearXNG MCP server. "
                        "Run: pip install iflow-mcp_searxng-simple-mcp"
                    )
            
            # Filter by specified MCP servers if provided
            mcp_servers = kwargs.get("mcp_servers")
            if mcp_servers:
                search_tools = [
                    tool for tool in search_tools
                    if tool["server"] in mcp_servers
                ]
                if not search_tools:
                    raise SearchAPIException(
                        f"No search tools available from specified MCP servers: {', '.join(mcp_servers)}"
                    )
                logger.info(f"Filtered to {len(search_tools)} tool(s) from servers: {', '.join(mcp_servers)}")
            
            # Allow user to specify specific server/tool
            server_name = kwargs.get("server_name")
            tool_name = kwargs.get("tool_name")
            
            # Select tool to use
            selected_tool = None
            
            if server_name and tool_name:
                # Use specified tool
                for tool in search_tools:
                    if tool["server"] == server_name and tool["name"] == tool_name:
                        selected_tool = tool
                        break
                
                if not selected_tool:
                    raise SearchAPIException(
                        f"MCP tool '{tool_name}' not found on server '{server_name}'"
                    )
            else:
                # Auto-select first available search tool
                selected_tool = search_tools[0]
            
            logger.info(
                f"Using MCP search tool: {selected_tool['name']} "
                f"from server: {selected_tool['server']}"
            )
            
            # Prepare arguments based on tool's input schema
            arguments = self._prepare_mcp_arguments(
                selected_tool,
                query,
                num_results
            )
            
            # Call the MCP tool
            result = await self.mcp_client.call_tool(
                selected_tool["server"],
                selected_tool["name"],
                arguments
            )
            
            # Parse results
            search_results = self._parse_mcp_results(
                result,
                selected_tool["server"]
            )
            
            # Limit to requested number of results
            return search_results[:num_results]
        
        except MCPException as e:
            raise SearchAPIException(f"MCP search failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in MCP search: {e}")
            raise SearchAPIException(f"MCP search error: {str(e)}")
    
    def _prepare_mcp_arguments(
        self,
        tool: Dict[str, Any],
        query: str,
        num_results: int
    ) -> Dict[str, Any]:
        """
        Prepare arguments for MCP tool call based on its input schema
        
        Different MCP search tools may have different parameter names:
        - query, q, search_query
        - num_results, limit, max_results, count
        
        Args:
            tool: Tool information dictionary
            query: Search query
            num_results: Number of results
            
        Returns:
            Dictionary of arguments for the tool
        """
        input_schema = tool.get("inputSchema", {})
        properties = input_schema.get("properties", {})
        
        arguments = {}
        
        # Map query parameter
        query_params = ["query", "q", "search_query", "text", "search"]
        for param in query_params:
            if param in properties:
                arguments[param] = query
                break
        
        # If no query param found, use "query" as default
        if not any(param in arguments for param in query_params):
            arguments["query"] = query
        
        # Map num_results parameter
        limit_params = ["num_results", "limit", "max_results", "count", "n"]
        for param in limit_params:
            if param in properties:
                arguments[param] = num_results
                break
        
        logger.debug(f"Prepared MCP arguments: {arguments}")
        
        return arguments
    
    def _parse_mcp_results(
        self,
        result: Any,
        server_name: str
    ) -> List[SearchResult]:
        """
        Parse MCP tool results into unified SearchResult format
        
        MCP tools may return results in different formats:
        - List of dictionaries
        - Dictionary with "results" key
        - Text content that needs parsing
        
        Args:
            result: Raw result from MCP tool
            server_name: Name of the MCP server
            
        Returns:
            List of SearchResult objects
        """
        search_results = []
        
        try:
            # Handle different result formats
            
            # Case 1: Result has content attribute (MCP standard response)
            if hasattr(result, "content"):
                content = result.content
                
                # Content is a list of content items
                if isinstance(content, list) and len(content) > 0:
                    first_item = content[0]
                    
                    # Text content - try to parse as JSON
                    if hasattr(first_item, "text"):
                        import json
                        try:
                            parsed = json.loads(first_item.text)
                            return self._parse_mcp_results(parsed, server_name)
                        except json.JSONDecodeError:
                            # Not JSON, treat as plain text
                            logger.warning("MCP result is plain text, cannot parse")
                            return []
            
            # Case 2: Result is a dictionary
            if isinstance(result, dict):
                # Check for common result keys
                if "results" in result:
                    results_data = result["results"]
                elif "items" in result:
                    results_data = result["items"]
                elif "data" in result:
                    results_data = result["data"]
                else:
                    # Treat the whole dict as a single result
                    results_data = [result]
                
                # Parse each result item
                if isinstance(results_data, list):
                    for item in results_data:
                        parsed_result = self._parse_single_result(item, server_name)
                        if parsed_result:
                            search_results.append(parsed_result)
            
            # Case 3: Result is a list
            elif isinstance(result, list):
                for item in result:
                    parsed_result = self._parse_single_result(item, server_name)
                    if parsed_result:
                        search_results.append(parsed_result)
            
            logger.info(f"Parsed {len(search_results)} results from MCP")
            
        except Exception as e:
            logger.error(f"Error parsing MCP results: {e}")
        
        return search_results
    
    def _parse_single_result(
        self,
        item: Dict[str, Any],
        server_name: str
    ) -> Optional[SearchResult]:
        """
        Parse a single search result item
        
        Args:
            item: Result item dictionary
            server_name: Name of the MCP server
            
        Returns:
            SearchResult object or None if parsing fails
        """
        try:
            # Extract title (various possible keys)
            title = (
                item.get("title") or
                item.get("name") or
                item.get("heading") or
                "Untitled"
            )
            
            # Extract URL (various possible keys)
            url = (
                item.get("url") or
                item.get("link") or
                item.get("href") or
                ""
            )
            
            # Extract snippet/description (various possible keys)
            snippet = (
                item.get("snippet") or
                item.get("description") or
                item.get("content") or
                item.get("text") or
                item.get("summary") or
                ""
            )
            
            # Only create result if we have at least title or snippet
            if title or snippet:
                return SearchResult(
                    title=title,
                    url=url,
                    snippet=snippet,
                    source=f"mcp:{server_name}"
                )
        
        except Exception as e:
            logger.warning(f"Failed to parse result item: {e}")
        
        return None
    
    async def _search_via_serpapi(
        self,
        query: str,
        num_results: int,
        **kwargs
    ) -> List[SearchResult]:
        """
        Execute search via SerpAPI
        
        Note: This is a placeholder implementation.
        Requires serpapi package: pip install google-search-results
        
        Args:
            query: Search query
            num_results: Maximum number of results
            **kwargs: Additional SerpAPI parameters
            
        Returns:
            List of SearchResult objects
            
        Raises:
            SearchAPIException: If SerpAPI search fails
        """
        if not self.serpapi_key:
            raise SearchAPIException("SerpAPI key not configured")
        
        try:
            # Import SerpAPI client
            try:
                from serpapi import GoogleSearch
            except ImportError:
                raise SearchAPIException(
                    "SerpAPI package not installed. "
                    "Install with: pip install google-search-results"
                )
            
            # Prepare search parameters
            params = {
                "q": query,
                "api_key": self.serpapi_key,
                "num": num_results,
                **kwargs
            }
            
            # Execute search
            search = GoogleSearch(params)
            results = search.get_dict()
            
            # Parse results
            search_results = []
            
            if "organic_results" in results:
                for item in results["organic_results"][:num_results]:
                    search_results.append(SearchResult(
                        title=item.get("title", ""),
                        url=item.get("link", ""),
                        snippet=item.get("snippet", ""),
                        source="serpapi"
                    ))
            
            logger.info(f"SerpAPI returned {len(search_results)} results")
            
            return search_results
        
        except Exception as e:
            logger.error(f"SerpAPI search failed: {e}")
            raise SearchAPIException(f"SerpAPI error: {str(e)}")
    
    async def _search_via_tavily(
        self,
        query: str,
        num_results: int,
        **kwargs
    ) -> List[SearchResult]:
        """
        Execute search via Tavily API
        
        Note: This is a placeholder implementation.
        Requires tavily-python package: pip install tavily-python
        
        Args:
            query: Search query
            num_results: Maximum number of results
            **kwargs: Additional Tavily parameters
            
        Returns:
            List of SearchResult objects
            
        Raises:
            SearchAPIException: If Tavily search fails
        """
        if not self.tavily_key:
            raise SearchAPIException("Tavily API key not configured")
        
        try:
            # Import Tavily client
            try:
                from tavily import TavilyClient
            except ImportError:
                raise SearchAPIException(
                    "Tavily package not installed. "
                    "Install with: pip install tavily-python"
                )
            
            # Create client and execute search
            client = TavilyClient(api_key=self.tavily_key)
            response = client.search(
                query=query,
                max_results=num_results,
                **kwargs
            )
            
            # Parse results
            search_results = []
            
            if "results" in response:
                for item in response["results"]:
                    search_results.append(SearchResult(
                        title=item.get("title", ""),
                        url=item.get("url", ""),
                        snippet=item.get("content", ""),
                        source="tavily"
                    ))
            
            logger.info(f"Tavily returned {len(search_results)} results")
            
            return search_results
        
        except Exception as e:
            logger.error(f"Tavily search failed: {e}")
            raise SearchAPIException(f"Tavily error: {str(e)}")
    
    def format_results_for_llm(
        self,
        results: List[SearchResult],
        max_length: int = 4000
    ) -> str:
        """
        Format search results for LLM consumption
        
        Creates a structured text representation of search results
        that can be included in LLM prompts.
        
        Args:
            results: List of SearchResult objects
            max_length: Maximum character length of formatted output
            
        Returns:
            Formatted string suitable for LLM prompts
        """
        if not results:
            return "No search results found."
        
        formatted_parts = [
            f"Search Results ({len(results)} items):",
            "=" * 50,
            ""
        ]
        
        for i, result in enumerate(results, 1):
            result_text = [
                f"Result {i}:",
                f"Title: {result.title}",
                f"URL: {result.url}",
                f"Content: {result.snippet}",
                "-" * 40
            ]
            
            formatted_parts.extend(result_text)
        
        full_text = "\n".join(formatted_parts)
        
        # Truncate if too long
        if len(full_text) > max_length:
            full_text = full_text[:max_length] + "\n... (truncated)"
        
        return full_text
    
    def list_available_providers(self) -> List[str]:
        """
        List all available search providers
        
        Returns:
            List of provider names
        """
        return self.available_providers.copy()
    
    async def list_mcp_search_tools(self) -> List[Dict[str, str]]:
        """
        List all available MCP search tools
        
        Returns:
            List of tool information dictionaries
            
        Raises:
            SearchAPIException: If MCP client not configured
        """
        if not self.mcp_client:
            raise SearchAPIException("MCP client not configured")
        
        try:
            return await self.mcp_client.list_search_tools_async()
        except Exception as e:
            logger.error(f"Failed to list MCP search tools: {e}")
            raise SearchAPIException(f"Failed to list MCP tools: {str(e)}")
    
    def get_provider_status(self) -> Dict[str, bool]:
        """
        Get status of all search providers
        
        Returns:
            Dictionary mapping provider names to availability status
        """
        return {
            "serpapi": bool(self.serpapi_key),
            "tavily": bool(self.tavily_key),
            "mcp": bool(self.mcp_client)
        }


# Global search service instance
_search_service: Optional[SearchService] = None


def get_search_service(
    serpapi_key: Optional[str] = None,
    tavily_key: Optional[str] = None,
    mcp_client: Optional[MCPClient] = None
) -> SearchService:
    """
    Get or create global search service instance
    
    Args:
        serpapi_key: Optional SerpAPI key
        tavily_key: Optional Tavily API key
        mcp_client: Optional MCP client instance
        
    Returns:
        SearchService instance
    """
    global _search_service
    
    # Reinitialize if parameters provided
    if any([serpapi_key, tavily_key, mcp_client]):
        _search_service = SearchService(
            serpapi_key=serpapi_key,
            tavily_key=tavily_key,
            mcp_client=mcp_client
        )
    elif _search_service is None:
        # Create with no providers (will need to be reinitialized)
        _search_service = SearchService()
    
    return _search_service
