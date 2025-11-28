"""
Innovation API endpoints - LangChain Enhanced
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
import logging
import json
import asyncio

from ..models import get_db
from ..schemas.innovation import (
    InnovationGenerateRequest,
    InnovationGenerateResponse,
    InnovationRateRequest,
    InnovationRateResponse,
    InnovationResponse,
    InnovationListResponse
)
from ..schemas.config import ErrorResponse
from ..schemas.history import HistoryCreate
from ..services.langchain_integration_service import get_langchain_integration_service
from ..services.langchain_analysis_service import LangChainAnalysisService
from ..services.history_service import HistoryService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/innovation",
    tags=["innovation"]
)

# Timeout for innovation operations (90 seconds)
INNOVATION_TIMEOUT = 90


def _get_innovation_service(db: Session = Depends(get_db)) -> LangChainAnalysisService:
    """
    Get LangChain innovation service instance
    
    Args:
        db: Database session
        
    Returns:
        LangChainAnalysisService instance
        
    Raises:
        HTTPException: If service cannot be initialized
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        return integration_service.analysis_service
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to initialize innovation service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service initialization failed: {str(e)}"
        )


async def _save_innovation_history(
    db: Session,
    user_id: str,
    request_data: dict,
    response_data: dict
):
    """
    Save innovation request and response to history
    
    Args:
        db: Database session
        user_id: User identifier
        request_data: Request parameters
        response_data: Innovation results
    """
    try:
        history_service = HistoryService(db)
        history_record = HistoryCreate(
            user_id=user_id,
            analysis_type="innovation_generation",
            request_data=json.dumps(request_data, ensure_ascii=False),
            response_data=json.dumps(response_data, ensure_ascii=False)
        )
        history_service.create_history(history_record)
    except Exception as e:
        logger.error(f"Failed to save innovation history: {e}")
        # Don't fail the innovation if history saving fails


@router.post("/generate", response_model=InnovationGenerateResponse)
async def generate_innovation(
    request: InnovationGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    生成产品创新方案 - LangChain Enhanced
    
    基于LangChain的智能Agent，结合市场趋势、消费者洞察和竞品分析，
    生成具有创新性的产品开发方案
    
    Args:
        request: 创新生成请求
        
    Returns:
        InnovationGenerateResponse: 生成的创新方案
    """
    try:
        innovation_service = _get_innovation_service(db)
        
        # Convert request to dict for history saving
        request_data = request.dict()
        
        # Generate innovation using LangChain
        result = await asyncio.wait_for(
            innovation_service.generate_innovation(
                product_category=request.product_category,
                target_market=request.target_market,
                innovation_type=request.innovation_type,
                constraints=request.constraints,
                inspiration_sources=request.inspiration_sources,
                innovation_depth=request.innovation_depth
            ),
            timeout=INNOVATION_TIMEOUT
        )
        
        # Save to history
        await _save_innovation_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            request_data=request_data,
            response_data=result.dict()
        )
        
        # Convert to response format
        return InnovationGenerateResponse(
            success=True,
            innovation_id=result.get("innovation_id"),
            title=result.get("title"),
            description=result.get("description"),
            features=result.get("features", []),
            market_potential=result.get("market_potential"),
            feasibility_score=result.get("feasibility_score"),
            innovation_score=result.get("innovation_score"),
            target_audience=result.get("target_audience"),
            estimated_timeline=result.get("estimated_timeline"),
            required_resources=result.get("required_resources"),
            competitive_advantages=result.get("competitive_advantages"),
            next_steps=result.get("next_steps"),
            supporting_data=result.get("supporting_data")
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Innovation generation timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Innovation generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Innovation generation failed: {str(e)}"
        )


@router.post("/rate", response_model=InnovationRateResponse)
async def rate_innovation(
    request: InnovationRateRequest,
    db: Session = Depends(get_db)
):
    """
    评估创新方案 - LangChain Enhanced
    
    使用LangChain的Chain和结构化输出，对创新方案进行多维度评估
    
    Args:
        request: 创新评估请求
        
    Returns:
        InnovationRateResponse: 评估结果
    """
    try:
        innovation_service = _get_innovation_service(db)
        
        # Rate innovation using LangChain
        result = await asyncio.wait_for(
            innovation_service.rate_innovation(
                innovation_id=request.innovation_id,
                innovation_content=request.innovation_content,
                evaluation_criteria=request.evaluation_criteria,
                market_context=request.market_context
            ),
            timeout=INNOVATION_TIMEOUT
        )
        
        # Convert to response format
        return InnovationRateResponse(
            success=True,
            innovation_id=request.innovation_id,
            overall_score=result.get("overall_score"),
            criteria_scores=result.get("criteria_scores", {}),
            strengths=result.get("strengths", []),
            weaknesses=result.get("weaknesses", []),
            recommendations=result.get("recommendations", []),
            market_fit_score=result.get("market_fit_score"),
            feasibility_score=result.get("feasibility_score"),
            innovation_score=result.get("innovation_score"),
            risk_factors=result.get("risk_factors", []),
            improvement_areas=result.get("improvement_areas", [])
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Innovation rating timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Innovation rating failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Innovation rating failed: {str(e)}"
        )


@router.get("/{innovation_id}", response_model=InnovationResponse)
async def get_innovation(
    innovation_id: str,
    db: Session = Depends(get_db)
):
    """
    获取创新方案详情 - LangChain Enhanced
    
    Args:
        innovation_id: 创新方案ID
        db: 数据库会话
        
    Returns:
        InnovationResponse: 创新方案详情
    """
    try:
        innovation_service = _get_innovation_service(db)
        
        # Get innovation details using LangChain
        result = await innovation_service.get_innovation_details(innovation_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Innovation not found"
            )
        
        # Convert to response format
        return InnovationResponse(
            innovation_id=innovation_id,
            title=result.get("title"),
            description=result.get("description"),
            features=result.get("features", []),
            market_potential=result.get("market_potential"),
            feasibility_score=result.get("feasibility_score"),
            innovation_score=result.get("innovation_score"),
            target_audience=result.get("target_audience"),
            estimated_timeline=result.get("estimated_timeline"),
            required_resources=result.get("required_resources"),
            competitive_advantages=result.get("competitive_advantages"),
            next_steps=result.get("next_steps"),
            ratings=result.get("ratings", []),
            created_at=result.get("created_at"),
            updated_at=result.get("updated_at")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get innovation {innovation_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get innovation: {str(e)}"
        )


@router.get("/", response_model=InnovationListResponse)
async def list_innovations(
    skip: int = 0,
    limit: int = 20,
    category: Optional[str] = None,
    market: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取创新方案列表 - LangChain Enhanced
    
    Args:
        skip: 跳过的记录数
        limit: 返回的最大记录数
        category: 产品类别筛选
        market: 目标市场筛选
        db: 数据库会话
        
    Returns:
        InnovationListResponse: 创新方案列表
    """
    try:
        innovation_service = _get_innovation_service(db)
        
        # List innovations using LangChain
        result = await innovation_service.list_innovations(
            skip=skip,
            limit=limit,
            category=category,
            market=market
        )
        
        # Convert to response format
        innovations = []
        for item in result.get("innovations", []):
            innovations.append(InnovationResponse(
                innovation_id=item.get("innovation_id"),
                title=item.get("title"),
                description=item.get("description"),
                features=item.get("features", []),
                market_potential=item.get("market_potential"),
                feasibility_score=item.get("feasibility_score"),
                innovation_score=item.get("innovation_score"),
                target_audience=item.get("target_audience"),
                estimated_timeline=item.get("estimated_timeline"),
                required_resources=item.get("required_resources"),
                competitive_advantages=item.get("competitive_advantages"),
                next_steps=item.get("next_steps"),
                ratings=item.get("ratings", []),
                created_at=item.get("created_at"),
                updated_at=item.get("updated_at")
            ))
        
        return InnovationListResponse(
            innovations=innovations,
            total=result.get("total", 0),
            skip=skip,
            limit=limit
        )
        
    except Exception as e:
        logger.error(f"Failed to list innovations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list innovations: {str(e)}"
        )


@router.get("/types/innovation-types")
async def get_innovation_types():
    """
    获取支持的创新类型
    
    Returns:
        支持的创新类型和描述
    """
    return {
        "innovation_types": [
            {
                "type": "product",
                "name": "产品创新",
                "description": "开发新产品或改进现有产品功能",
                "examples": ["新口味开发", "包装改进", "功能增强"]
            },
            {
                "type": "process",
                "name": "流程创新",
                "description": "改进生产流程或运营方式",
                "examples": ["生产效率提升", "成本优化", "质量控制改进"]
            },
            {
                "type": "marketing",
                "name": "营销创新",
                "description": "创新营销策略和推广方式",
                "examples": ["数字营销", "社交媒体策略", "体验营销"]
            },
            {
                "type": "business_model",
                "name": "商业模式创新",
                "description": "重新设计商业模式和价值主张",
                "examples": ["订阅模式", "平台经济", "循环经济"]
            }
        ],
        "langchain_features": [
            "Agent驱动创新",
            "多维度评估",
            "结构化输出",
            "链式处理",
            "智能推荐"
        ]
    }


@router.get("/status")
async def get_innovation_status():
    """
    获取创新服务状态
    
    Returns:
        创新服务状态和能力
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if integration_service.initialized:
            return {
                "status": "active",
                "service_type": "langchain_enhanced",
                "features": {
                    "agent_innovation": True,
                    "structured_evaluation": True,
                    "chain_processing": True,
                    "multi_criteria_rating": True,
                    "intelligent_recommendations": True
                },
                "supported_types": [
                    "product", "process", "marketing", "business_model"
                ],
                "evaluation_criteria": [
                    "feasibility", "innovation", "market_fit", 
                    "profitability", "sustainability", "scalability"
                ]
            }
        else:
            return {
                "status": "inactive",
                "service_type": "langchain_enhanced",
                "message": "LangChain services not initialized. Check configuration."
            }
            
    except Exception as e:
        logger.error(f"Failed to get innovation status: {e}")
        return {
            "status": "error",
            "message": f"Failed to get status: {str(e)}"
        }