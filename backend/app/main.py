from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .models import init_db
from .api.config import router as config_router
from .api.projects import router as projects_router
from .api.analysis import router as analysis_router
from .api.innovation import router as innovation_router
from .api.documents import router as documents_router
from .api.history import router as history_router
from .api.favorites import router as favorites_router
from .api.export_import import router as export_import_router

app = FastAPI(
    title="食品产品经理助手 API",
    description="AI驱动的食品产品开发助手",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite默认端口
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(config_router)
app.include_router(projects_router)
app.include_router(analysis_router)
app.include_router(innovation_router)
app.include_router(documents_router)
app.include_router(history_router)
app.include_router(favorites_router)
app.include_router(export_import_router)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on application startup"""
    init_db()

@app.get("/")
async def root():
    return {"message": "食品产品经理助手 API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
