"""
Analysis API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
import logging
import asyncio

from ..schemas.analysis import (
    MarketTrendsRequest,
    CompetitorAnalysisRequest,
    ConsumerInsightsRequest,
    IngredientAnalysisRequest,
    AnalysisResponse,
)
from ..schemas.history import HistoryCreate
from ..services import (
    AnalysisService,
    AnalysisException,
    LLMService,
    LLMAPIException,
    SearchService,
    get_search_service,
    get_config_service,
    get_mcp_client,
)
from ..services.history_service import HistoryService
from ..models import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


# Timeout for analysis operations (90 seconds as per requirements)
ANALYSIS_TIMEOUT = 90


def _get_analysis_service() -> AnalysisService:
    """
    Get or create analysis service with LLM and Search services
    
    Returns:
        AnalysisService instance
        
    Raises:
        HTTPException: If services cannot be initialized
    """
    try:
        # Get configuration
        config_service = get_config_service()
        llm_providers = config_service.get_llm_providers()
        search_providers = config_service.get_search_providers()
        mcp_servers = config_service.get_mcp_servers()
        
        # Check if at least one LLM provider is configured
        if not llm_providers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No LLM providers configured. Please configure at least one LLM provider in settings."
            )
        
        # Initialize LLM service
        llm_service = LLMService(llm_providers)
        
        # Initialize Search service
        serpapi_key = search_providers.get("serpapi", {}).get("api_key") if search_providers.get("serpapi", {}).get("enabled") else None
        tavily_key = search_providers.get("tavily", {}).get("api_key") if search_providers.get("tavily", {}).get("enabled") else None
        mcp_client = get_mcp_client(mcp_servers) if mcp_servers else None
        
        search_service = get_search_service(
            serpapi_key=serpapi_key,
            tavily_key=tavily_key,
            mcp_client=mcp_client
        )
        
        # Create analysis service
        analysis_service = AnalysisService(
            llm_service=llm_service,
            search_service=search_service
        )
        
        return analysis_service
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to initialize analysis service: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize analysis service: {str(e)}"
        )


@router.post("/market-trends", response_model=AnalysisResponse)
async def analyze_market_trends(
    request: MarketTrendsRequest,
    db: Session = Depends(get_db)
):
    """
    分析市场趋势
    
    基于搜索结果和LLM分析，生成市场趋势报告，包含：
    - 市场概况总结
    - 关键趋势
    - 市场机会
    - 潜在风险
    
    Args:
        request: 市场趋势分析请求
        db: 数据库会话
        
    Returns:
        分析结果，包含搜索结果和结构化分析
        
    Raises:
        HTTPException: 如果分析失败或超时
    """
    try:
        logger.info(f"Market trends analysis request: {request.query}")
        
        # Get analysis service
        analysis_service = _get_analysis_service()
        
        # Perform analysis with timeout
        try:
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
            
            logger.info(f"Market trends analysis completed for query: {request.query}")
            
            # Record history
            try:
                import json
                history_service = HistoryService(db)
                history_service.create_history_record(HistoryCreate(
                    action_type="market_trends",
                    query=request.query,
                    result_id=result.get("id"),
                    result_data=json.dumps(result, ensure_ascii=False)
                ))
            except Exception as e:
                logger.warning(f"Failed to record history: {e}")
            
            return AnalysisResponse(**result)
            
        except asyncio.TimeoutError:
            logger.error(f"Market trends analysis timed out for query: {request.query}")
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Analysis timed out after {ANALYSIS_TIMEOUT} seconds. Please try again with a more specific query."
            )
    
    except HTTPException:
        raise
    except AnalysisException as e:
        logger.error(f"Analysis error: {e}")
        # If the error is about search, provide more detailed guidance
        if "No MCP search tools available" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"搜索失败: {str(e)}. 请安装SearXNG MCP服务器: pip install iflow-mcp_searxng-simple-mcp"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except LLMAPIException as e:
        logger.error(f"LLM API error: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM API error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in market trends analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/competitor", response_model=AnalysisResponse)
async def analyze_competitor(
    request: CompetitorAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    分析竞品
    
    基于搜索结果和LLM分析，生成竞品分析报告，包含：
    - 竞品概况
    - 竞争优势
    - 竞争劣势
    - 对比分析
    - 竞争策略建议
    
    Args:
        request: 竞品分析请求
        db: 数据库会话
        
    Returns:
        分析结果，包含搜索结果和结构化分析
        
    Raises:
        HTTPException: 如果分析失败或超时
    """
    try:
        logger.info(f"Competitor analysis request: {request.competitor_name}")
        
        # Get analysis service
        analysis_service = _get_analysis_service()
        
        # Perform analysis with timeout
        try:
            result = await asyncio.wait_for(
                analysis_service.analyze_competitor(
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
            
            logger.info(f"Competitor analysis completed for: {request.competitor_name}")
            
            # Record history
            try:
                import json
                history_service = HistoryService(db)
                history_service.create_history_record(HistoryCreate(
                    action_type="competitor",
                    query=request.competitor_name,
                    result_id=result.get("id"),
                    result_data=json.dumps(result, ensure_ascii=False)
                ))
            except Exception as e:
                logger.warning(f"Failed to record history: {e}")
            
            return AnalysisResponse(**result)
            
        except asyncio.TimeoutError:
            logger.error(f"Competitor analysis timed out for: {request.competitor_name}")
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Analysis timed out after {ANALYSIS_TIMEOUT} seconds. Please try again."
            )
    
    except HTTPException:
        raise
    except AnalysisException as e:
        logger.error(f"Analysis error: {e}")
        # If the error is about search, provide more detailed guidance
        if "No MCP search tools available" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"搜索失败: {str(e)}. 请安装SearXNG MCP服务器: pip install iflow-mcp_searxng-simple-mcp"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except LLMAPIException as e:
        logger.error(f"LLM API error: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM API error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in competitor analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/consumer-insights", response_model=AnalysisResponse)
async def analyze_consumer_insights(
    request: ConsumerInsightsRequest,
    db: Session = Depends(get_db)
):
    """
    分析消费者洞察
    
    基于搜索结果和LLM分析，生成消费者洞察报告，包含：
    - 人口统计特征
    - 心理特征与生活方式
    - 痛点与需求
    - 产品偏好
    - 产品开发建议
    
    Args:
        request: 消费者洞察分析请求
        db: 数据库会话
        
    Returns:
        分析结果，包含搜索结果和结构化分析
        
    Raises:
        HTTPException: 如果分析失败或超时
    """
    try:
        logger.info(f"Consumer insights analysis request: {request.target_audience}")
        
        # Get analysis service
        analysis_service = _get_analysis_service()
        
        # Perform analysis with timeout
        try:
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
            
            logger.info(f"Consumer insights analysis completed for: {request.target_audience}")
            
            # Record history
            try:
                import json
                history_service = HistoryService(db)
                history_service.create_history_record(HistoryCreate(
                    action_type="consumer_insights",
                    query=request.target_audience,
                    result_id=result.get("id"),
                    result_data=json.dumps(result, ensure_ascii=False)
                ))
            except Exception as e:
                logger.warning(f"Failed to record history: {e}")
            
            return AnalysisResponse(**result)
            
        except asyncio.TimeoutError:
            logger.error(f"Consumer insights analysis timed out for: {request.target_audience}")
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Analysis timed out after {ANALYSIS_TIMEOUT} seconds. Please try again."
            )
    
    except HTTPException:
        raise
    except AnalysisException as e:
        logger.error(f"Analysis error: {e}")
        # If the error is about search, provide more detailed guidance
        if "No MCP search tools available" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"搜索失败: {str(e)}. 请安装SearXNG MCP服务器: pip install iflow-mcp_searxng-simple-mcp"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except LLMAPIException as e:
        logger.error(f"LLM API error: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM API error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in consumer insights analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/ingredient", response_model=AnalysisResponse)
async def analyze_ingredient(
    request: IngredientAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    分析食品成分
    
    基于搜索结果和LLM分析，生成成分分析报告，包含：
    - 成分基本信息
    - 营养与功能特性
    - 应用场景
    - 配方建议
    - 过敏原信息
    - 法规限制
    
    Args:
        request: 成分分析请求
        db: 数据库会话
        
    Returns:
        分析结果，包含搜索结果和结构化分析
        
    Raises:
        HTTPException: 如果分析失败或超时
    """
    try:
        logger.info(f"Ingredient analysis request: {request.ingredient_name}")
        
        # Get analysis service
        analysis_service = _get_analysis_service()
        
        # Perform analysis with timeout
        try:
            result = await asyncio.wait_for(
                analysis_service.analyze_ingredient(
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
            
            logger.info(f"Ingredient analysis completed for: {request.ingredient_name}")
            
            # Record history
            try:
                import json
                history_service = HistoryService(db)
                history_service.create_history_record(HistoryCreate(
                    action_type="ingredient",
                    query=request.ingredient_name,
                    result_id=result.get("id"),
                    result_data=json.dumps(result, ensure_ascii=False)
                ))
            except Exception as e:
                logger.warning(f"Failed to record history: {e}")
            
            return AnalysisResponse(**result)
            
        except asyncio.TimeoutError:
            logger.error(f"Ingredient analysis timed out for: {request.ingredient_name}")
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Analysis timed out after {ANALYSIS_TIMEOUT} seconds. Please try again."
            )
    
    except HTTPException:
        raise
    except AnalysisException as e:
        logger.error(f"Analysis error: {e}")
        # If the error is about search, provide more detailed guidance
        if "No MCP search tools available" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"搜索失败: {str(e)}. 请安装SearXNG MCP服务器: pip install iflow-mcp_searxng-simple-mcp"
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except LLMAPIException as e:
        logger.error(f"LLM API error: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM API error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in ingredient analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )
