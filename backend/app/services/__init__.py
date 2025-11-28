"""
Services module - LangChain Enhanced
"""
from .config_service import ConfigService, get_config_service

# LangChain Services
from .langchain_llm_service import LangChainLLMService, LangChainLLMException
from .langchain_mcp_service import LangChainMCPService, get_langchain_mcp_service
from .langchain_mcp_service import MCPException as LangChainMCPException
from .langchain_search_service import LangChainSearchService, LangChainSearchException, get_langchain_search_service
from .langchain_search_service import SearchService, SearchResult, SearchAPIException  # Legacy compatibility
from .langchain_analysis_service import LangChainAnalysisService, LangChainAnalysisException
from .langchain_config_service import LangChainConfigService, get_langchain_config_service
from .langchain_integration_service import get_langchain_integration_service

# Legacy services for backward compatibility
from .document_service import DocumentService, DocumentException
from .project_service import ProjectService, ProjectException
from .export_import_service import ExportImportService, ExportImportException
from .favorite_service import FavoriteService, FavoriteException
from .history_service import HistoryService, HistoryException
from .innovation_service import InnovationService, InnovationException

__all__ = [
    # Config services
    "ConfigService",
    "get_config_service",
    
    # LangChain Core Services
    "LangChainLLMService",
    "LangChainLLMException",
    "LangChainMCPService", 
    "LangChainMCPException",
    "get_langchain_mcp_service",
    "LangChainSearchService",
    "LangChainSearchException", 
    "get_langchain_search_service",
    "LangChainAnalysisService",
    "LangChainAnalysisException",
    "LangChainConfigService",
    "get_langchain_config_service",
    "get_langchain_integration_service",
    
    # Legacy search compatibility
    "SearchService",
    "SearchResult", 
    "SearchAPIException",
    
    # Legacy services
    "DocumentService",
    "DocumentException",
    "ProjectService", 
    "ProjectException",
    "ExportImportService",
    "ExportImportException",
    "FavoriteService",
    "FavoriteException", 
    "HistoryService",
    "HistoryException",
    "InnovationService",
    "InnovationException",
]
