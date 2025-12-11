"""
LangChain-based Search Service
Enhanced search with LangChain integration and traditional search providers
"""
from typing import List, Dict, Any, Optional, Union
import logging
import requests
import asyncio
import json
from dataclasses import dataclass
from datetime import datetime

from .langchain_mcp_service import LangChainMCPService

logger = logging.getLogger(__name__)

# LangChain imports (simplified for 1.1.0+)
from langchain_core.tools import BaseTool, tool
from langchain_core.callbacks import AsyncCallbackHandler

# Try to import community tools
try:
    from langchain_community.tools import DuckDuckGoSearchRun, DuckDuckGoSearchResults
except ImportError:
    DuckDuckGoSearchRun = None
    DuckDuckGoSearchResults = None

# Try to import retrievers
try:
    from langchain.retrievers import PubMedRetriever, WikipediaRetriever
except ImportError:
    PubMedRetriever = None
    WikipediaRetriever = None

# Try to import chains
try:
    from langchain.chains import RetrievalQA
except ImportError:
    RetrievalQA = None

# Legacy search service compatibility class
class SearchService:
    """Simple search service for compatibility"""
    
    def __init__(self, serpapi_key=None, tavily_key=None, mcp_client=None):
        """
        Initialize search service for compatibility
        
        Args:
            serpapi_key: SerpAPI key
            tavily_key: Tavily API key  
            mcp_client: MCP client instance
        """
        self.serpapi_key = serpapi_key
        self.tavily_key = tavily_key
        self.mcp_client = mcp_client
        self.logger = logging.getLogger(__name__)
    
    @property
    def available_providers(self) -> List[str]:
        """Get list of available providers"""
        providers = []
        if self.tavily_key:
            providers.append("tavily")
        if self.serpapi_key:
            providers.append("serpapi")
        return providers

    def get_provider_status(self):
        """Get provider status for health check"""
        return {
            "serpapi": bool(self.serpapi_key),
            "tavily": bool(self.tavily_key),
            "mcp": bool(self.mcp_client)
        }

    async def search(self, query: str, provider: str = "auto", num_results: int = 10, **kwargs) -> List['SearchResult']:
        """
        Execute search using traditional providers
        """
        if provider == "auto":
            provider = self._auto_select_provider()
            
        if provider == "tavily" and self.tavily_key:
            return await self._search_tavily(query, num_results)
        elif provider in ["serpapi", "google"] and self.serpapi_key:
            return await self._search_serpapi(query, num_results)
        else:
             self.logger.warning(f"Search provider '{provider}' requested but not available/configured")
             return []

    def _auto_select_provider(self):
        if self.tavily_key:
            return "tavily"
        if self.serpapi_key:
            return "serpapi"
        return "none"

    async def _search_tavily(self, query: str, num_results: int) -> List['SearchResult']:
        """Search using Tavily API"""
        try:
            loop = asyncio.get_event_loop()
            
            def _do_request():
                payload = {
                    "api_key": self.tavily_key,
                    "query": query,
                    "search_depth": "basic",
                    "max_results": num_results
                }
                response = requests.post("https://api.tavily.com/search", json=payload, timeout=10)
                response.raise_for_status()
                return response.json()

            data = await loop.run_in_executor(None, _do_request)
            
            results = []
            for item in data.get("results", []):
                results.append(SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    snippet=item.get("content", ""),
                    source="tavily"
                ))
            return results
            
        except Exception as e:
            self.logger.error(f"Tavily search failed: {e}")
            raise SearchAPIException(f"Tavily search failed: {str(e)}")

    async def _search_serpapi(self, query: str, num_results: int) -> List['SearchResult']:
        """Search using SerpAPI"""
        try:
            loop = asyncio.get_event_loop()
            
            def _do_request():
                params = {
                    "api_key": self.serpapi_key,
                    "q": query,
                    "num": num_results,
                    "engine": "google"
                }
                response = requests.get("https://serpapi.com/search", params=params, timeout=10)
                response.raise_for_status()
                return response.json()

            data = await loop.run_in_executor(None, _do_request)
            
            results = []
            organic_results = data.get("organic_results", [])
            for item in organic_results:
                results.append(SearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    source="serpapi"
                ))
            return results
            
        except Exception as e:
            self.logger.error(f"SerpAPI search failed: {e}")
            raise SearchAPIException(f"SerpAPI search failed: {str(e)}")

class SearchResult:
    """Simple search result for compatibility"""
    def __init__(self, title: str, url: str, snippet: str, source: str):
        self.title = title
        self.url = url
        self.snippet = snippet
        self.source = source
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "source": self.source
        }

class SearchAPIException(Exception):
    """Search API exception for compatibility"""
    pass

class LangChainSearchException(Exception):
    """LangChain search exception"""
    pass

@dataclass
class EnhancedSearchResult:
    """Enhanced search result with LangChain integration"""
    title: str
    url: str
    snippet: str
    source: str
    relevance_score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "source": self.source,
            "relevance_score": self.relevance_score,
            "metadata": self.metadata or {}
        }


class LangChainSearchService:
    """
    LangChain-enhanced search service combining multiple search sources
    
    This service provides:
    - MCP tool integration via LangChain
    - Traditional search API compatibility
    - Built-in LangChain search tools (DuckDuckGo, Wikipedia, PubMed)
    - Advanced retrieval and filtering capabilities
    """
    
    def __init__(
        self,
        serpapi_key: Optional[str] = None,
        tavily_key: Optional[str] = None,
        mcp_service: Optional[LangChainMCPService] = None,
        enable_langchain_tools: bool = True
    ):
        """
        Initialize LangChain search service
        
        Args:
            serpapi_key: Optional SerpAPI key
            tavily_key: Optional Tavily API key
            mcp_service: Optional LangChain MCP service instance
            enable_langchain_tools: Whether to enable built-in LangChain search tools
        """
        self.serpapi_key = serpapi_key
        self.tavily_key = tavily_key
        self.mcp_service = mcp_service
        self.enable_langchain_tools = enable_langchain_tools
        
        # Initialize traditional search service for compatibility
        self.traditional_search = SearchService(
            serpapi_key=serpapi_key,
            tavily_key=tavily_key,
            mcp_client=mcp_service.mcp_client if mcp_service else None
        )
        
        # Initialize LangChain search tools
        self.langchain_tools: Dict[str, BaseTool] = {}
        self._init_langchain_tools()
        
        logger.info(f"Initialized LangChain search service with {len(self.langchain_tools)} tools")
    
    def _init_langchain_tools(self):
        """Initialize built-in LangChain search tools"""
        if not self.enable_langchain_tools:
            return
        
        try:
            # DuckDuckGo search
            self.langchain_tools["duckduckgo"] = DuckDuckGoSearchRun()
            self.langchain_tools["duckduckgo_results"] = DuckDuckGoSearchResults()
            
            # Wikipedia search
            if WikipediaRetriever is not None:
                try:
                    self.langchain_tools["wikipedia"] = WikipediaRetriever()
                    logger.info("Initialized Wikipedia search tool")
                except Exception as e:
                    logger.warning(f"Failed to initialize Wikipedia tool: {e}")
            else:
                logger.warning("WikipediaRetriever not available - wikipedia search tool disabled")
            
            # PubMed search (for academic content)
            if PubMedRetriever is not None:
                try:
                    self.langchain_tools["pubmed"] = PubMedRetriever()
                    logger.info("Initialized PubMed search tool")
                except Exception as e:
                    logger.warning(f"Failed to initialize PubMed tool: {e}")
            else:
                logger.warning("PubMedRetriever not available - pubmed search tool disabled")
            
            logger.info(f"Initialized {len(self.langchain_tools)} LangChain search tools")
            
        except Exception as e:
            logger.error(f"Failed to initialize LangChain tools: {e}")
    
    async def search(
        self,
        query: str,
        provider: str = "auto",
        num_results: int = 10,
        **kwargs
    ) -> List[EnhancedSearchResult]:
        """
        Enhanced search with multiple providers
        
        Args:
            query: Search query
            provider: Provider to use ("auto", "mcp", "serpapi", "tavily", "duckduckgo", "wikipedia", "pubmed", "all")
            num_results: Maximum number of results
            **kwargs: Additional provider-specific parameters
            
        Returns:
            List of EnhancedSearchResult objects
        """
        if not query or not query.strip():
            raise SearchAPIException("Search query cannot be empty")
        
        logger.info(f"Executing enhanced search with provider '{provider}' for: {query}")
        
        try:
            if provider == "auto":
                provider = self._auto_select_provider()
            
            if provider == "all":
                return await self._search_all_providers(query, num_results, **kwargs)
            elif provider.startswith("mcp"):
                return await self._search_via_langchain_mcp(query, num_results, **kwargs)
            elif provider in self.langchain_tools:
                return await self._search_via_langchain_tool(provider, query, num_results, **kwargs)
            else:
                # Fallback to traditional search
                traditional_results = await self.traditional_search.search(
                    query=query,
                    provider=provider,
                    num_results=num_results,
                    **kwargs
                )
                return [self._enhance_search_result(r) for r in traditional_results]
                
        except Exception as e:
            logger.error(f"Enhanced search failed: {e}")
            raise SearchAPIException(f"Enhanced search failed: {str(e)}")
    
    def _auto_select_provider(self) -> str:
        """Automatically select the best available search provider"""
        # Priority: MCP > DuckDuckGo > Traditional APIs
        
        if self.mcp_service and self.mcp_service.search_tools:
            return "mcp"
        elif "duckduckgo" in self.langchain_tools:
            return "duckduckgo"
        elif self.traditional_search.available_providers:
            return self.traditional_search._auto_select_provider()
        else:
            return "duckduckgo"  # Always available as fallback
    
    async def _search_all_providers(
        self,
        query: str,
        num_results: int,
        **kwargs
    ) -> List[EnhancedSearchResult]:
        """Search across all available providers and merge results"""
        all_results = []
        
        # Search with each provider
        providers_to_try = ["mcp", "duckduckgo"]
        
        # Add traditional providers
        if self.traditional_search.available_providers:
            providers_to_try.extend(self.traditional_search.available_providers)
        
        for provider in providers_to_try:
            try:
                if provider == "mcp" and self.mcp_service:
                    results = await self._search_via_langchain_mcp(query, num_results, **kwargs)
                elif provider in self.langchain_tools:
                    results = await self._search_via_langchain_tool(provider, query, num_results, **kwargs)
                else:
                    traditional_results = await self.traditional_search.search(
                        query=query,
                        provider=provider,
                        num_results=num_results,
                        **kwargs
                    )
                    results = [self._enhance_search_result(r) for r in traditional_results]
                
                all_results.extend(results)
                
            except Exception as e:
                logger.warning(f"Provider {provider} failed in multi-provider search: {e}")
                continue
        
        # Deduplicate and rank results
        return self._deduplicate_and_rank(all_results, num_results)
    
    async def _search_via_langchain_mcp(
        self,
        query: str,
        num_results: int,
        **kwargs
    ) -> List[EnhancedSearchResult]:
        """Search using MCP tools via LangChain service"""
        if not self.mcp_service:
            # Try to get MCP service if not already available
            from .langchain_mcp_service import get_langchain_mcp_service
            self.mcp_service = get_langchain_mcp_service()
            
            # If still not available or not initialized, try to initialize
            if not self.mcp_service.initialized:
                try:
                    await self.mcp_service.initialize_tools()
                except Exception as e:
                     logger.warning(f"Failed to auto-initialize MCP tools: {e}")
            
            # If still not available
            if not self.mcp_service:
                 raise SearchAPIException("MCP service not configured")
        
        try:
            mcp_results = await self.mcp_service.search_with_mcp(
                query=query,
                max_results=num_results,
                **kwargs
            )
            
            return [
                EnhancedSearchResult(
                    title=result.get("title", ""),
                    url=result.get("url", ""),
                    snippet=result.get("snippet", ""),
                    source=result.get("source", "mcp"),
                    metadata=result
                )
                for result in mcp_results
            ]
            
        except Exception as e:
            logger.error(f"MCP search failed: {e}")
            raise SearchAPIException(f"MCP search failed: {str(e)}")
    
    async def _search_via_langchain_tool(
        self,
        tool_name: str,
        query: str,
        num_results: int,
        **kwargs
    ) -> List[EnhancedSearchResult]:
        """Search using a specific LangChain tool"""
        if tool_name not in self.langchain_tools:
            raise SearchAPIException(f"LangChain tool not available: {tool_name}")
        
        tool = self.langchain_tools[tool_name]
        
        try:
            if isinstance(tool, (DuckDuckGoSearchRun, DuckDuckGoSearchResults)):
                result = await tool.arun(query)
                return self._parse_duckduckgo_results(result, tool_name)
            
            elif isinstance(tool, (WikipediaRetriever, PubMedRetriever)):
                results = tool.get_relevant_documents(query)
                return self._parse_retriever_results(results, tool_name)
            
            else:
                # Generic tool execution
                result = await tool.arun(query)
                return self._parse_generic_results(result, tool_name)
                
        except Exception as e:
            logger.error(f"LangChain tool {tool_name} failed: {e}")
            raise SearchAPIException(f"LangChain tool failed: {str(e)}")
    
    def _parse_duckduckgo_results(
        self,
        result: str,
        tool_name: str
    ) -> List[EnhancedSearchResult]:
        """Parse DuckDuckGo search results"""
        results = []
        
        try:
            # DuckDuckGoSearchResults returns a JSON-like string
            if isinstance(result, str):
                import json
                try:
                    parsed = json.loads(result)
                    if isinstance(parsed, list):
                        for item in parsed:
                            results.append(self._create_enhanced_result(item, tool_name))
                except json.JSONDecodeError:
                    # DuckDuckGoSearchRun returns plain text
                    results.append(EnhancedSearchResult(
                        title="Search Result",
                        url="",
                        snippet=result[:500],
                        source=tool_name
                    ))
            
        except Exception as e:
            logger.error(f"Error parsing DuckDuckGo results: {e}")
            results.append(EnhancedSearchResult(
                title="Parse Error",
                url="",
                snippet=f"Failed to parse results: {str(e)}",
                source=tool_name
            ))
        
        return results
    
    def _parse_retriever_results(
        self,
        documents: List,
        tool_name: str
    ) -> List[EnhancedSearchResult]:
        """Parse results from retriever-based tools (Wikipedia, PubMed)"""
        results = []
        
        for doc in documents:
            results.append(EnhancedSearchResult(
                title=getattr(doc, 'title', 'Document'),
                url=getattr(doc, 'metadata', {}).get('source', ''),
                snippet=getattr(doc, 'page_content', str(doc))[:500],
                source=tool_name,
                metadata=getattr(doc, 'metadata', {})
            ))
        
        return results
    
    def _parse_generic_results(
        self,
        result: Any,
        tool_name: str
    ) -> List[EnhancedSearchResult]:
        """Parse results from generic tools"""
        results = []
        
        if isinstance(result, list):
            for item in result:
                results.append(self._create_enhanced_result(item, tool_name))
        else:
            results.append(self._create_enhanced_result(result, tool_name))
        
        return results
    
    def _create_enhanced_result(
        self,
        item: Dict[str, Any],
        source: str
    ) -> EnhancedSearchResult:
        """Create an EnhancedSearchResult from raw item"""
        return EnhancedSearchResult(
            title=item.get("title", item.get("name", "Untitled")),
            url=item.get("url", item.get("link", "")),
            snippet=item.get("snippet", item.get("content", item.get("description", ""))),
            source=source,
            metadata=item
        )
    
    def _enhance_search_result(self, result: SearchResult) -> EnhancedSearchResult:
        """Convert traditional SearchResult to EnhancedSearchResult"""
        return EnhancedSearchResult(
            title=result.title,
            url=result.url,
            snippet=result.snippet,
            source=result.source,
            metadata=result.to_dict()
        )
    
    def _deduplicate_and_rank(
        self,
        results: List[EnhancedSearchResult],
        max_results: int
    ) -> List[EnhancedSearchResult]:
        """Deduplicate and rank search results"""
        if not results:
            return []
        
        # Simple deduplication based on URL and title similarity
        seen_urls = set()
        seen_titles = set()
        unique_results = []
        
        for result in results:
            # URL-based deduplication
            url_key = result.url.lower().strip()
            if url_key and url_key in seen_urls:
                continue
            
            # Title-based deduplication (for results without URLs)
            title_key = result.title.lower().strip()
            if not url_key and title_key in seen_titles:
                continue
            
            if url_key:
                seen_urls.add(url_key)
            seen_titles.add(title_key)
            
            # Assign relevance score based on source priority
            result.relevance_score = self._calculate_relevance_score(result)
            unique_results.append(result)
        
        # Sort by relevance score and limit
        unique_results.sort(key=lambda x: x.relevance_score or 0, reverse=True)
        return unique_results[:max_results]
    
    def _calculate_relevance_score(self, result: EnhancedSearchResult) -> float:
        """Calculate relevance score based on source and content"""
        base_score = 0.5
        
        # Source preferences
        source_scores = {
            "mcp": 0.9,
            "wikipedia": 0.8,
            "pubmed": 0.85,
            "duckduckgo": 0.7,
            "serpapi": 0.6,
            "tavily": 0.65
        }
        
        base_score = source_scores.get(result.source, 0.5)
        
        # Boost for results with more content
        if result.snippet and len(result.snippet) > 100:
            base_score += 0.1
        
        # Boost for results with URLs
        if result.url:
            base_score += 0.1
        
        return min(base_score, 1.0)
    
    def format_results_for_llm(
        self,
        results: List[EnhancedSearchResult],
        max_length: int = 4000
    ) -> str:
        """
        Format enhanced search results for LLM consumption
        
        Args:
            results: List of EnhancedSearchResult objects
            max_length: Maximum character length
            
        Returns:
            Formatted string suitable for LLM prompts
        """
        if not results:
            return "No search results found."
        
        formatted_parts = [
            f"Enhanced Search Results ({len(results)} items):",
            "=" * 50,
            ""
        ]
        
        for i, result in enumerate(results, 1):
            # Include relevance score if available
            score_info = f" (Score: {result.relevance_score:.2f})" if result.relevance_score else ""
            
            result_text = [
                f"Result {i}{score_info}:",
                f"Title: {result.title}",
                f"Source: {result.source}",
            ]
            
            if result.url:
                result_text.append(f"URL: {result.url}")
            
            result_text.extend([
                f"Content: {result.snippet}",
                "-" * 40
            ])
            
            formatted_parts.extend(result_text)
        
        full_text = "\n".join(formatted_parts)
        
        # Truncate if too long
        if len(full_text) > max_length:
            full_text = full_text[:max_length] + "\n... (truncated)"
        
        return full_text
    
    def get_available_providers(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all available search providers"""
        providers = {}
        
        # Traditional providers
        traditional_providers = self.traditional_search.get_provider_status()
        for name, available in traditional_providers.items():
            providers[name] = {
                "type": "traditional",
                "available": available
            }
        
        # LangChain tools
        for name, tool in self.langchain_tools.items():
            providers[name] = {
                "type": "langchain",
                "available": True,
                "description": getattr(tool, 'description', f"LangChain {name} tool")
            }
        
        # MCP tools
        if self.mcp_service:
            mcp_tools = self.mcp_service.get_search_tools_info()
            for tool_info in mcp_tools:
                tool_name = f"mcp:{tool_info['server_name']}:{tool_info['name']}"
                providers[tool_name] = {
                    "type": "mcp",
                    "available": True,
                    "description": tool_info['description'],
                    "server_name": tool_info['server_name']
                }
        
        return providers
    
    def get_langchain_tools(self) -> List[BaseTool]:
        """Get all available LangChain search tools as BaseTool instances"""
        return list(self.langchain_tools.values())

# Global service instance
_langchain_search_service: Optional[LangChainSearchService] = None

def get_langchain_search_service(
    serpapi_key: Optional[str] = None,
    tavily_key: Optional[str] = None,
    mcp_service: Optional[LangChainMCPService] = None,
    enable_langchain_tools: bool = True
) -> LangChainSearchService:
    """
    Get or create global LangChain search service instance
    
    Args:
        serpapi_key: Optional SerpAPI key
        tavily_key: Optional Tavily API key
        mcp_service: Optional LangChain MCP service
        enable_langchain_tools: Whether to enable built-in search tools
        
    Returns:
        LangChainSearchService instance
    """
    global _langchain_search_service
    
    if _langchain_search_service is None:
        _langchain_search_service = LangChainSearchService(
            serpapi_key=serpapi_key,
            tavily_key=tavily_key,
            mcp_service=mcp_service,
            enable_langchain_tools=enable_langchain_tools
        )
    
    return _langchain_search_service