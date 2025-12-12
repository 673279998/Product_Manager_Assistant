from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import sys
from pathlib import Path

# Setup logging with UTF-8 encoding support
import io
import locale

def setup_logging_environment():
    """设置日志环境，确保中文正确显示"""
    # 检测当前系统的编码
    system_encoding = locale.getpreferredencoding()
    
    # 如果是Windows系统，尝试设置控制台编码
    if sys.platform == 'win32':
        try:
            # 设置控制台输出流的编码为UTF-8
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
            
            # 尝试设置控制台代码页为UTF-8（65001）
            import subprocess
            result = subprocess.run(['chcp', '65001'], shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"控制台代码页已设置为UTF-8: {result.stdout.strip()}")
            else:
                print(f"控制台代码页设置失败，使用系统编码: {system_encoding}")
        except Exception as e:
            print(f"Windows编码设置异常: {e}")
    
    print(f"系统编码: {system_encoding}")
    print(f"标准输出编码: {sys.stdout.encoding}")
    return system_encoding

# 初始化日志环境
system_encoding = setup_logging_environment()

log_file = Path(__file__).resolve().parent.parent.parent / "logs" / "backend.log"

# Ensure log directory exists
log_file.parent.mkdir(parents=True, exist_ok=True)

# 创建处理程序
handlers = []

try:
    handlers.append(logging.FileHandler(log_file, encoding='utf-8'))
except PermissionError:
    # If backend.log is locked, create a new log file with timestamp
    import time
    timestamp = int(time.time())
    new_log_file = log_file.parent / f"backend_{timestamp}.log"
    print(f"Warning: Could not write to {log_file} (Permission Denied). Using {new_log_file} instead.")
    handlers.append(logging.FileHandler(new_log_file, encoding='utf-8'))


# 为StreamHandler设置UTF-8编码
if sys.platform == 'win32':
    # Windows系统使用明确的UTF-8编码
    stream_handler = logging.StreamHandler(stream=sys.stdout)
    stream_handler.encoding = 'utf-8'
    handlers.append(stream_handler)
else:
    # 其他系统使用默认编码
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.encoding = 'utf-8'
    handlers.append(stream_handler)

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=handlers
)

# Reduce noise from third-party libraries
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

from .models import init_db
from .services.langchain_integration_service import initialize_langchain_services

# LangChain Enhanced API routers
from .api.config import router as config_router  # Now LangChain enhanced
from .api.langchain_config import router as langchain_config_router
from .api.langchain_analysis import router as langchain_analysis_router
from .api.analysis import router as analysis_router
from .api.documents import router as documents_router
from .api.innovation import router as innovation_router

# Legacy service routers (updated to use LangChain)
from .api.projects import router as projects_router
from .api.history import router as history_router
from .api.favorites import router as favorites_router
from .api.export_import import router as export_import_router

app = FastAPI(
    title="食品产品经理助手 API - LangChain Enhanced",
    description="AI驱动的食品产品开发助手 - 完全基于LangChain框架重构",
    version="2.0.0"
)

from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    print(f"Global exception handler caught: {exc}")
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "detail": str(exc)},
    )

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite默认端口
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include LangChain enhanced routers
app.include_router(config_router)  # Now fully LangChain enhanced
app.include_router(langchain_config_router)
app.include_router(langchain_analysis_router)
app.include_router(analysis_router)
app.include_router(documents_router)
app.include_router(innovation_router)

# Include legacy service routers (for non-core functionality)
app.include_router(projects_router)
app.include_router(history_router)
app.include_router(favorites_router)
app.include_router(export_import_router)

# Initialize database and LangChain services on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables and LangChain services on application startup"""
    # Trigger reload check
    # Initialize database
    init_db()
    
    # Initialize LangChain services
    try:
        from .services.langchain_integration_service import get_langchain_integration_service
        from .services.langchain_config_service import get_langchain_config_service
        
        # Get integration service and check if MCP servers are configured
        integration_service = get_langchain_integration_service()
        config_service = get_langchain_config_service()
        
        mcp_servers = config_service.get_mcp_servers()
        
        # Initialize default search tools if no MCP servers are configured
        # Disabled per user request to remove built-in example MCPs
        # if not mcp_servers:
        #     print("No MCP servers found, initializing default search tools...")
        #     try:
        #         config_service.initialize_default_search_tools()
        #         print("Default search tools initialized successfully")
        #     except Exception as e:
        #         print(f"Failed to initialize default search tools: {e}")
        
        # Initialize LangChain services
        await initialize_langchain_services()
        print("LangChain services initialized successfully")
        
    except Exception as e:
        print(f"LangChain services initialization failed: {e}")
        print("   The application will continue with basic functionality")
        print("   Check configuration and restart to enable LangChain features")

@app.get("/")
async def root():
    return {
        "message": "食品产品经理助手 API - LangChain Enhanced",
        "version": "2.0.0",
        "features": {
            "original_api": True,
            "langchain_api": True,
            "backward_compatibility": True
        }
    }

@app.get("/health")
async def health_check():
    """Enhanced health check including LangChain services"""
    try:
        from .services.langchain_integration_service import get_langchain_integration_service
        
        # Get service health
        integration_service = get_langchain_integration_service()
        
        if integration_service.initialized:
            health_status = await integration_service.health_check()
            return {
                "status": "healthy",
                "services": "fully_initialized",
                "langchain_health": health_status
            }
        else:
            return {
                "status": "degraded",
                "services": "basic_only",
                "message": "LangChain services not initialized"
            }
            
    except Exception as e:
        return {
            "status": "basic_healthy",
            "services": "database_only",
            "langchain_error": str(e)
        }

@app.get("/api/v1/info")
async def api_info():
    """API version and feature information"""
    return {
        "api_version": "2.0.0",
        "framework": "LangChain Enhanced",
        "available_endpoints": {
            "original": {
                "config": "/api/config/*",
                "analysis": "/api/analysis/*",
                "projects": "/api/projects/*",
                "innovation": "/api/innovation/*",
                "documents": "/api/documents/*",
                "history": "/api/history/*",
                "favorites": "/api/favorites/*",
                "export_import": "/api/export_import/*"
            },
            "langchain": {
                "config": "/api/langchain/config/*",
                "analysis": "/api/langchain/analysis/*"
            }
        },
        "features": [
            "Multi-LLM provider support via LangChain",
            "Enhanced MCP tool integration",
            "Structured output with Pydantic models",
            "Agent-based autonomous analysis",
            "Advanced search with multiple providers",
            "Retrieval-augmented generation (RAG)",
            "Chain orchestration",
            "Backward compatibility with original API"
        ],
        "migration_status": {
            "original_api": "maintained",
            "langchain_api": "active",
            "recommendation": "Use LangChain API for new features"
        }
    }
