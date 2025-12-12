"""
Analysis API endpoints - LangChain Enhanced
"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
import logging
import asyncio
import json
from typing import Optional

from ..schemas.analysis import (
    MarketTrendsRequest,
    CompetitorAnalysisRequest,
    ConsumerInsightsRequest,
    IngredientAnalysisRequest,
    AnalysisResponse,
)
from ..schemas.history import HistoryCreate
from ..services.langchain_analysis_service import LangChainAnalysisService
from ..services.langchain_integration_service import get_langchain_integration_service
from ..services.langchain_search_service import get_langchain_search_service
from ..services.history_service import HistoryService
from ..models import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

# Timeout for analysis operations (300 seconds for long-running AI tasks)
ANALYSIS_TIMEOUT = 300


def _get_langchain_analysis_service() -> LangChainAnalysisService:
    """
    Get or create LangChain analysis service
    
    Returns:
        LangChainAnalysisService instance
        
    Raises:
        HTTPException: If services cannot be initialized
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        return integration_service.analysis_service
        
    except Exception as e:
        logger.error(f"Failed to initialize LangChain analysis service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service initialization failed: {str(e)}"
        )


def _get_search_service():
    """
    Get or create LangChain enhanced search service
    """
    try:
        integration_service = get_langchain_integration_service()
        return integration_service.search_service
    except Exception as e:
        logger.error(f"Failed to get LangChain search service: {e}")
        # Fallback to basic search service
        return get_langchain_search_service()


async def _save_history(
    db: Session,
    user_id: str,
    analysis_type: str,
    request_data: dict,
    response_data: dict
):
    """
    Save analysis request and response to history
    
    Args:
        db: Database session
        user_id: User identifier
        analysis_type: Type of analysis performed
        request_data: Request parameters
        response_data: Analysis results
    """
    try:
        history_service = HistoryService(db)
        
        # Extract query from request data
        query = request_data.get('query')
        if not query:
            # Try other common fields based on analysis type
            query = (
                request_data.get('competitor_name') or 
                request_data.get('target_audience') or 
                request_data.get('ingredient_name') or 
                "Unknown Query"
            )

        history_record = HistoryCreate(
            action_type=analysis_type,
            query=query,
            result_id=response_data.get('id'),
            result_data=json.dumps(response_data, ensure_ascii=False)
        )
        history_service.create_history_record(history_record)
    except Exception as e:
        logger.error(f"Failed to save history: {e}")
        # Don't fail the analysis if history saving fails


@router.post("/market-trends", response_model=AnalysisResponse)
async def analyze_market_trends(
    request: MarketTrendsRequest,
    db: Session = Depends(get_db)
):
    """
    分析市场趋势 - LangChain Enhanced
    
    基于搜索结果和LangChain分析，生成市场趋势报告，包含：
    - 市场概况总结
    - 关键趋势
    - 市场机会
    - 消费者洞察
    """
    try:
        analysis_service = _get_langchain_analysis_service()
        
        # Convert request to dict for history saving
        request_data = request.dict()
        
        # Perform market trends analysis using LangChain
        result = await asyncio.wait_for(
            analysis_service.analyze_market_trends(
                query=request.query,
                llm_provider=request.llm_provider,
                project_id=request.project_id,
                db=db,
                search_provider=request.search_provider,
                num_results=request.num_results,
                mcp_servers=request.mcp_servers
            ),
            timeout=ANALYSIS_TIMEOUT
        )
        
        # Save to history
        await _save_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            analysis_type="market_trends",
            request_data=request_data,
            response_data=result
        )
        
        # Convert to response format - result is already a dict from langchain service
        response_type = result.get("type", "market_trends")
        # Normalize type for frontend
        if response_type in ["market_trends_langchain", "market_trends_agent"]:
            response_type = "market_trends"
            
        return AnalysisResponse(
            id=result.get("id"),
            type=response_type,
            query=result.get("query", request.query),
            search_results=result.get("search_results", []),
            analysis=result.get("analysis", {}),
            created_at=result.get("created_at", "")
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Analysis timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Market trends analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Market trends analysis failed: {str(e)}"
        )


@router.post("/competitor-analysis", response_model=AnalysisResponse)
async def analyze_competitors(
    request: CompetitorAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    竞争对手分析 - LangChain Enhanced
    
    分析指定竞争对手的产品、市场策略、优势劣势等
    """
    try:
        analysis_service = _get_langchain_analysis_service()
        
        # Convert request to dict for history saving
        request_data = request.dict()
        
        # Perform competitor analysis using LangChain
        result = await asyncio.wait_for(
            analysis_service.analyze_competitor_advanced(
                competitor_name=request.competitor_name,
                llm_provider=request.llm_provider,
                project_id=request.project_id,
                db=db,
                search_provider=request.search_provider,
                num_results=request.num_results,
                mcp_servers=request.mcp_servers
            ),
            timeout=ANALYSIS_TIMEOUT
        )
        
        # Save to history
        await _save_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            analysis_type="competitor_analysis",
            request_data=request_data,
            response_data=result
        )
        
        # Convert to response format - result is already a dict from langchain service
        response_type = result.get("type", "competitor_analysis")
        # Normalize type for frontend
        if response_type in ["competitor_analysis_langchain", "competitor_analysis", "competitor_analysis_agent"]:
            response_type = "competitor"
            
        return AnalysisResponse(
            id=result.get("id"),
            type=response_type,
            query=result.get("query", request.competitor_name),
            search_results=result.get("search_results", []),
            analysis=result.get("analysis", {}),
            created_at=result.get("created_at", "")
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Analysis timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Competitor analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Competitor analysis failed: {str(e)}"
        )


@router.post("/consumer-insights", response_model=AnalysisResponse)
async def analyze_consumer_insights(
    request: ConsumerInsightsRequest,
    db: Session = Depends(get_db)
):
    """
    消费者洞察分析 - LangChain Enhanced
    
    分析目标消费群体的特征、偏好、行为模式等
    """
    try:
        analysis_service = _get_langchain_analysis_service()
        
        # Convert request to dict for history saving
        request_data = request.dict()
        
        # Perform consumer insights analysis using LangChain
        result = await asyncio.wait_for(
            analysis_service.analyze_consumer_insights(
                target_audience=request.target_audience,
                llm_provider=request.llm_provider,
                project_id=request.project_id,
                db=db,
                search_provider=request.search_provider,
                num_results=request.num_results,
                mcp_servers=request.mcp_servers
            ),
            timeout=ANALYSIS_TIMEOUT
        )
        
        # Save to history
        await _save_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            analysis_type="consumer_insights",
            request_data=request_data,
            response_data=result
        )
        
        # Convert to response format - result is already a dict from langchain service
        response_type = result.get("type", "consumer_insights")
        # Normalize type for frontend
        if response_type in ["consumer_insights_langchain", "consumer_insights_agent"]:
            response_type = "consumer_insights"
            
        return AnalysisResponse(
            id=result.get("id"),
            type=response_type,
            query=result.get("query", request.target_audience),
            search_results=result.get("search_results", []),
            analysis=result.get("analysis", {}),
            created_at=result.get("created_at", "")
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Analysis timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Consumer insights analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Consumer insights analysis failed: {str(e)}"
        )


@router.post("/ingredient-analysis", response_model=AnalysisResponse)
async def analyze_ingredients(
    request: IngredientAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    成分分析 - LangChain Enhanced
    
    分析产品成分的营养价值、安全性、市场趋势等
    """
    try:
        analysis_service = _get_langchain_analysis_service()
        
        # Convert request to dict for history saving
        request_data = request.dict()
        
        # Perform ingredient analysis using LangChain
        result = await asyncio.wait_for(
            analysis_service.analyze_ingredients(
                ingredient_name=request.ingredient_name,
                llm_provider=request.llm_provider,
                project_id=request.project_id,
                db=db,
                search_provider=request.search_provider,
                num_results=request.num_results,
                mcp_servers=request.mcp_servers
            ),
            timeout=ANALYSIS_TIMEOUT
        )
        
        # Save to history
        await _save_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            analysis_type="ingredient_analysis",
            request_data=request_data,
            response_data=result
        )
        
        # Convert to response format - result is already a dict from langchain service
        response_type = result.get("type", "ingredient_analysis")
        # Normalize type for frontend
        if response_type in ["ingredient_analysis_langchain", "ingredient_analysis", "ingredient_langchain", "ingredient_agent"]:
            response_type = "ingredient"
            
        return AnalysisResponse(
            id=result.get("id"),
            type=response_type,
            query=result.get("query", request.ingredient_name),
            search_results=result.get("search_results", []),
            analysis=result.get("analysis", {}),
            created_at=result.get("created_at", "")
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Analysis timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Ingredient analysis failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingredient analysis failed: {str(e)}"
        )


@router.get("/analysis-types")
async def get_analysis_types():
    """
    获取支持的分析类型
    
    Returns:
        List of available analysis types with descriptions
    """
    return {
        "analysis_types": [
            {
                "type": "market_trends",
                "name": "市场趋势分析",
                "description": "分析市场概况、关键趋势、机会和消费者洞察",
                "required_fields": ["product_category", "target_market"],
                "optional_fields": ["analysis_depth", "focus_areas"]
            },
            {
                "type": "competitor_analysis", 
                "name": "竞争对手分析",
                "description": "分析竞争对手的产品、策略、优势劣势",
                "required_fields": ["competitors", "product_category"],
                "optional_fields": ["analysis_areas", "competitive_landscape"]
            },
            {
                "type": "consumer_insights",
                "name": "消费者洞察分析", 
                "description": "分析目标消费群体的特征、偏好、行为模式",
                "required_fields": ["target_audience", "product_category"],
                "optional_fields": ["research_areas", "demographic_focus"]
            },
            {
                "type": "ingredient_analysis",
                "name": "成分分析",
                "description": "分析产品成分的营养价值、安全性、市场趋势",
                "required_fields": ["ingredients", "analysis_type"],
                "optional_fields": ["market_context", "regulatory_framework"]
            }
        ],
        "langchain_features": [
            "结构化输出",
            "智能Agent分析",
            "链式处理",
            "多源搜索集成",
            "自动重试和错误处理"
        ]
    }


@router.get("/status")
async def get_analysis_status():
    """
    获取分析服务状态
    
    Returns:
        Analysis service status and capabilities
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if integration_service.initialized:
            return {
                "status": "active",
                "service_type": "langchain_enhanced",
                "features": {
                    "structured_output": True,
                    "agent_analysis": True,
                    "chain_processing": True,
                    "multi_provider_llm": True,
                    "enhanced_search": True,
                    "error_recovery": True
                },
                "available_llms": list(integration_service.llm_service.providers.keys()),
                "search_providers": await integration_service.search_service.get_available_providers(),
                "mcp_tools": len(integration_service.mcp_service.tools) if integration_service.mcp_service else 0
            }
        else:
            return {
                "status": "inactive",
                "service_type": "langchain_enhanced",
                "message": "LangChain services not initialized. Check configuration."
            }
            
    except Exception as e:
        logger.error(f"Failed to get analysis status: {e}")
        return {
            "status": "error",
            "message": f"Failed to get status: {str(e)}"
        }