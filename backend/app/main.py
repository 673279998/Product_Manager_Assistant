from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .models import init_db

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
