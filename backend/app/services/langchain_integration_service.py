"""
LangChain Integration Service
Main integration point for all LangChain-based services
"""
from typing import Dict, Any, Optional, List
import logging
from contextlib import asynccontextmanager

# Import all LangChain services
from .langchain_llm_service import get_langchain_llm_service, LangChainLLMService
from .langchain_mcp_service import get_langchain_mcp_service, LangChainMCPService
from .langchain_search_service import get_langchain_search_service, LangChainSearchService
from .langchain_analysis_service import get_langchain_analysis_service, LangChainAnalysisService
from .langchain_config_service import get_langchain_config_service, LangChainConfigService

# mcp_client was removed, we'll use None as fallback
def get_mcp_client(mcp_servers=None):
    """Get MCP client (currently returns None for simplified implementation)"""
    return None

logger = logging.getLogger(__name__)

from pathlib import Path

class LangChainIntegrationService:
    """
    Main integration service that coordinates all LangChain-based services
    
    This service provides:
    - Unified initialization of all LangChain components
    - Service lifecycle management
    - Cross-service communication
    - Configuration orchestration
    - Health monitoring
    """
    
    def __init__(self, config_file_path: str = None):
        """
        Initialize LangChain integration service
        
        Args:
            config_file_path: Path to configuration file
        """
        if config_file_path is None:
             # Calculate backend root from this file: backend/app/services/langchain_integration_service.py
            BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
            config_file_path = str(BACKEND_ROOT / "data" / "config.json")
            
        self.config_file_path = config_file_path
        self.initialized = False
        
        # Service instances
        self.config_service: Optional[LangChainConfigService] = None
        self.llm_service: Optional[LangChainLLMService] = None
        self.mcp_client = None
        self.mcp_service: Optional[LangChainMCPService] = None
        self.search_service: Optional[LangChainSearchService] = None
        self.analysis_service: Optional[LangChainAnalysisService] = None
        
        # Service status
        self.service_status: Dict[str, str] = {}
        
        logger.info("Created LangChain Integration Service")
    
    async def initialize(self, force_reinitialize: bool = False):
        """
        Initialize all LangChain services
        
        Args:
            force_reinitialize: Whether to force reinitialization
        """
        if self.initialized and not force_reinitialize:
            logger.info("LangChain services already initialized")
            return
        
        logger.info("Initializing LangChain integration service...")
        
        try:
            # Step 1: Initialize configuration service
            await self._init_config_service()
            
            # Step 2: Initialize LLM service
            await self._init_llm_service()
            
            # Step 3: Initialize MCP services
            await self._init_mcp_services()
            
            # Step 4: Initialize search service
            await self._init_search_service()
            
            # Step 5: Initialize analysis service
            await self._init_analysis_service()
            
            self.initialized = True
            logger.info("LangChain integration service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize LangChain services: {e}")
            raise
    
    async def _init_config_service(self):
        """Initialize configuration service"""
        try:
            self.config_service = get_langchain_config_service(self.config_file_path)
            self.service_status["config"] = "initialized"
            logger.debug("Configuration service initialized")
        except Exception as e:
            self.service_status["config"] = f"error: {str(e)}"
            raise
    
    async def _init_llm_service(self):
        """Initialize LLM service"""
        try:
            llm_config = self.config_service.get_provider_config_for_langchain("llm") or {}
            
            # Always initialize service, even with empty config
            self.llm_service = get_langchain_llm_service(llm_config)
            
            if llm_config:
                self.service_status["llm"] = "initialized"
                logger.info(f"LLM service initialized with {len(llm_config)} providers")
            else:
                self.service_status["llm"] = "no_providers"
                logger.warning("No LLM providers configured")
                
        except Exception as e:
            self.service_status["llm"] = f"error: {str(e)}"
            logger.error(f"Failed to initialize LLM service: {e}")
            raise
    
    async def _init_mcp_services(self):
        """Initialize MCP client and service"""
        try:
            # Initialize MCP client
            mcp_servers = self.config_service.get_mcp_servers() or {}
            
            # Always initialize client and service
            self.mcp_client = get_mcp_client(mcp_servers)
            self.mcp_service = get_langchain_mcp_service(self.mcp_client)
            
            if mcp_servers:
                # Initialize MCP tools
                await self.mcp_service.initialize_tools()
                
                self.service_status["mcp"] = "initialized"
                logger.info(f"MCP services initialized with {len(mcp_servers)} servers")
            else:
                self.service_status["mcp"] = "no_servers"
                logger.info("No MCP servers configured")
                
        except Exception as e:
            self.service_status["mcp"] = f"error: {str(e)}"
            logger.error(f"Failed to initialize MCP service: {e}")
            # Don't raise here, allow app to start without MCP
            logger.error(f"Failed to initialize MCP services: {e}")
            # Don't raise - MCP is optional
    
    async def _init_search_service(self):
        """Initialize search service"""
        try:
            search_config = self.config_service.get_provider_config_for_langchain("search")
            
            self.search_service = get_langchain_search_service(
                serpapi_key=search_config.get("serpapi_key"),
                tavily_key=search_config.get("tavily_key"),
                mcp_service=self.mcp_service,
                enable_langchain_tools=search_config.get("enable_langchain_tools", True)
            )
            
            self.service_status["search"] = "initialized"
            logger.info("Search service initialized")
            
        except Exception as e:
            self.service_status["search"] = f"error: {str(e)}"
            raise
    
    async def _init_analysis_service(self):
        """Initialize analysis service"""
        try:
            self.analysis_service = get_langchain_analysis_service(
                llm_service=self.llm_service,
                search_service=self.search_service,
                mcp_service=self.mcp_service
            )
            
            self.service_status["analysis"] = "initialized"
            logger.info("Analysis service initialized")
            
        except Exception as e:
            self.service_status["analysis"] = f"error: {str(e)}"
            raise
    
    async def reinitialize_service(self, service_name: str):
        """
        Reinitialize a specific service
        
        Args:
            service_name: Name of service to reinitialize ("llm", "mcp", "search", "analysis")
        """
        if service_name == "llm":
            await self._init_llm_service()
        elif service_name == "mcp":
            await self._init_mcp_services()
        elif service_name == "search":
            await self._init_search_service()
        elif service_name == "analysis":
            await self._init_analysis_service()
        else:
            raise ValueError(f"Unknown service: {service_name}")
        
        logger.info(f"Reinitialized service: {service_name}")
    
    async def health_check(self) -> Dict[str, Dict[str, Any]]:
        """
        Perform health check on all services
        
        Returns:
            Detailed health status for all services
        """
        health_status = {
            "overall": {"status": "healthy", "services_count": 0, "healthy_count": 0}
        }
        
        # Check each service
        services = {
            "config": self.config_service,
            "llm": self.llm_service,
            "mcp": self.mcp_service,
            "search": self.search_service,
            "analysis": self.analysis_service
        }
        
        for service_name, service_instance in services.items():
            service_health = await self._check_service_health(service_name, service_instance)
            health_status[service_name] = service_health
            
            if service_health["status"] == "healthy":
                health_status["overall"]["healthy_count"] += 1
            
            if service_instance is not None:
                health_status["overall"]["services_count"] += 1
        
        # Determine overall status
        if health_status["overall"]["healthy_count"] == health_status["overall"]["services_count"]:
            health_status["overall"]["status"] = "healthy"
        elif health_status["overall"]["healthy_count"] > 0:
            health_status["overall"]["status"] = "degraded"
        else:
            health_status["overall"]["status"] = "unhealthy"
        
        return health_status
    
    async def _check_service_health(self, service_name: str, service_instance) -> Dict[str, Any]:
        """Check health of individual service"""
        health_info = {
            "status": "unknown",
            "message": "",
            "details": {}
        }
        
        if service_instance is None:
            health_info["status"] = "not_initialized"
            health_info["message"] = f"Service {service_name} not initialized"
            return health_info
        
        try:
            if service_name == "config":
                # Config service health check
                test_config = self.config_service.get_langchain_settings()
                health_info["status"] = "healthy"
                health_info["message"] = "Configuration service working"
                health_info["details"]["settings_count"] = len(test_config)
            
            elif service_name == "llm":
                # LLM service health check
                providers = await self.llm_service.list_providers()
                if providers:
                    health_info["status"] = "healthy"
                    health_info["message"] = f"LLM service working with {len(providers)} providers"
                    health_info["details"]["providers"] = providers
                else:
                    health_info["status"] = "degraded"
                    health_info["message"] = "LLM service initialized but no providers configured"
            
            elif service_name == "mcp":
                # MCP service health check
                if self.mcp_service:
                    health_info["status"] = "healthy"
                    health_info["message"] = "MCP service available"
                    health_info["details"]["tools_count"] = len(self.mcp_service.search_tools) if hasattr(self.mcp_service, 'search_tools') else 0
                else:
                    health_info["status"] = "not_configured"
                    health_info["message"] = "MCP service not configured"
            
            elif service_name == "search":
                # Search service health check
                available_providers = self.search_service.get_available_providers()
                health_info["status"] = "healthy"
                health_info["message"] = f"Search service working with {len(available_providers)} providers"
                health_info["details"]["providers"] = list(available_providers.keys())
            
            elif service_name == "analysis":
                # Analysis service health check
                if self.llm_service and self.search_service:
                    health_info["status"] = "healthy"
                    health_info["message"] = "Analysis service working with dependencies"
                else:
                    health_info["status"] = "degraded"
                    health_info["message"] = "Analysis service missing dependencies"
            
        except Exception as e:
            health_info["status"] = "error"
            health_info["message"] = f"Health check failed: {str(e)}"
            health_info["details"]["error"] = str(e)
        
        return health_info
    
    def get_service_info(self) -> Dict[str, Any]:
        """Get information about all services"""
        return {
            "initialized": self.initialized,
            "service_status": self.service_status,
            "config_file_path": self.config_file_path,
            "services": {
                "config_service": self.config_service is not None,
                "llm_service": self.llm_service is not None,
                "mcp_client": self.mcp_client is not None,
                "mcp_service": self.mcp_service is not None,
                "search_service": self.search_service is not None,
                "analysis_service": self.analysis_service is not None
            }
        }
    
    # Service accessor methods
    def get_config_service(self) -> LangChainConfigService:
        """Get configuration service instance"""
        if not self.config_service:
            raise RuntimeError("Configuration service not initialized")
        return self.config_service
    
    def get_llm_service(self) -> LangChainLLMService:
        """Get LLM service instance"""
        if not self.llm_service:
            raise RuntimeError("LLM service not initialized")
        return self.llm_service
    
    def get_mcp_service(self) -> Optional[LangChainMCPService]:
        """Get MCP service instance (may be None if not configured)"""
        return self.mcp_service
    
    def get_search_service(self) -> LangChainSearchService:
        """Get search service instance"""
        if not self.search_service:
            raise RuntimeError("Search service not initialized")
        return self.search_service
    
    def get_analysis_service(self) -> LangChainAnalysisService:
        """Get analysis service instance"""
        if not self.analysis_service:
            raise RuntimeError("Analysis service not initialized")
        return self.analysis_service
    
    @asynccontextmanager
    async def managed_services(self):
        """
        Context manager for managed service lifecycle
        
        Usage:
            async with integration_service.managed_services():
                # Use services
                result = await service.some_method()
        """
        if not self.initialized:
            await self.initialize()
        
        try:
            yield self
        finally:
            # Cleanup if needed
            pass
    
    async def shutdown(self):
        """Shutdown all services gracefully"""
        logger.info("Shutting down LangChain integration service...")
        
        try:
            # Disconnect MCP connections
            if self.mcp_client:
                await self.mcp_client.disconnect_all_servers()
            
            # Clear service references
            self.llm_service = None
            self.mcp_service = None
            self.search_service = None
            self.analysis_service = None
            
            self.initialized = False
            logger.info("LangChain services shutdown completed")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

# Global integration service instance
_langchain_integration_service: Optional[LangChainIntegrationService] = None

def get_langchain_integration_service(config_file_path: str = None) -> LangChainIntegrationService:
    """
    Get or create global LangChain integration service instance
    
    Args:
        config_file_path: Path to configuration file
        
    Returns:
        LangChainIntegrationService instance
    """
    global _langchain_integration_service
    
    if _langchain_integration_service is None:
        _langchain_integration_service = LangChainIntegrationService(config_file_path)
    
    return _langchain_integration_service

async def initialize_langchain_services(config_file_path: str = None):
    """
    Initialize all LangChain services
    
    Args:
        config_file_path: Path to configuration file
    """
    integration_service = get_langchain_integration_service(config_file_path)
    await integration_service.initialize()

async def get_initialized_services():
    """
    Get initialized LangChain services
    
    Returns:
        Dictionary of service instances
    """
    integration_service = get_langchain_integration_service()
    
    if not integration_service.initialized:
        await integration_service.initialize()
    
    return {
        "config": integration_service.get_config_service(),
        "llm": integration_service.get_llm_service(),
        "mcp": integration_service.get_mcp_service(),
        "search": integration_service.get_search_service(),
        "analysis": integration_service.get_analysis_service()
    }