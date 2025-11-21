"""
Innovation API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
import logging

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
from ..services.innovation_service import InnovationService, InnovationException
from ..services.llm_service import LLMService
from ..services.config_service import ConfigService, get_config_service
from ..services.history_service import HistoryService


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/innovation",
    tags=["innovation"]
)


def get_innovation_service(db: Session = Depends(get_db)) -> InnovationService:
    """
    Dependency to get InnovationService instance
    
    Args:
        db: Database session
        
    Returns:
        InnovationService instance
        
    Raises:
        HTTPException: If service initialization fails
    """
    try:
        # Get config service through the global instance to ensure consistent configuration
        config_service = get_config_service()
        
        # Load LLM configuration
        llm_config = config_service.get_llm_providers()
        
        if not llm_config:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="未配置LLM提供商，请先在设置中配置"
            )
        
        # Initialize LLM service
        llm_service = LLMService(llm_config)
        
        # Initialize innovation service
        innovation_service = InnovationService(llm_service)
        
        return innovation_service
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to initialize innovation service: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"服务初始化失败: {str(e)}"
        )


@router.post(
    "/generate",
    response_model=InnovationGenerateResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    },
    summary="生成产品创新建议",
    description="基于产品类别、目标市场和约束条件，使用AI生成创新产品概念"
)
async def generate_innovations(
    request: InnovationGenerateRequest,
    db: Session = Depends(get_db),
    innovation_service: InnovationService = Depends(get_innovation_service)
):
    """
    Generate product innovation suggestions
    
    Args:
        request: Innovation generation request
        db: Database session
        innovation_service: Innovation service instance
        
    Returns:
        InnovationGenerateResponse with list of suggestions
        
    Raises:
        HTTPException: If generation fails
    """
    try:
        logger.info(f"Generating innovations for category: {request.category}, target: {request.target_market}")
        
        result = await innovation_service.generate_innovations(
            category=request.category,
            target_market=request.target_market,
            constraints=request.constraints or [],
            llm_provider=request.llm_provider,
            num_suggestions=request.num_suggestions,
            project_id=request.project_id,
            db=db
        )
        
        # Record history
        try:
            history_service = HistoryService(db)
            history_service.create_history_record(HistoryCreate(
                action_type="innovation",
                query=f"{request.category} - {request.target_market}",
                result_id=None  # Innovation generates multiple items, no single result_id
            ))
        except Exception as e:
            logger.warning(f"Failed to record history: {e}")
        
        return InnovationGenerateResponse(**result)
        
    except InnovationException as e:
        logger.error(f"Innovation generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in innovation generation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创新建议生成失败: {str(e)}"
        )


@router.post(
    "/{innovation_id}/rate",
    response_model=InnovationRateResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="评分创新建议",
    description="为创新建议添加评分和备注"
)
def rate_innovation(
    innovation_id: str,
    request: InnovationRateRequest,
    db: Session = Depends(get_db),
    innovation_service: InnovationService = Depends(get_innovation_service)
):
    """
    Rate an innovation suggestion
    
    Args:
        innovation_id: Innovation ID
        request: Rating request
        db: Database session
        innovation_service: Innovation service instance
        
    Returns:
        InnovationRateResponse with updated rating
        
    Raises:
        HTTPException: If rating fails or innovation not found
    """
    try:
        logger.info(f"Rating innovation {innovation_id}")
        
        result = innovation_service.rate_innovation(
            innovation_id=innovation_id,
            rating=request.rating,
            notes=request.notes,
            db=db
        )
        
        return InnovationRateResponse(**result)
        
    except InnovationException as e:
        logger.error(f"Innovation rating failed: {e}")
        if "不存在" in str(e):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in innovation rating: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"评分失败: {str(e)}"
        )


@router.get(
    "/{innovation_id}",
    response_model=InnovationResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="获取创新建议详情",
    description="根据ID获取单个创新建议的详细信息"
)
def get_innovation(
    innovation_id: str,
    db: Session = Depends(get_db),
    innovation_service: InnovationService = Depends(get_innovation_service)
):
    """
    Get a single innovation by ID
    
    Args:
        innovation_id: Innovation ID
        db: Database session
        innovation_service: Innovation service instance
        
    Returns:
        InnovationResponse with innovation details
        
    Raises:
        HTTPException: If innovation not found
    """
    try:
        innovation = innovation_service.get_innovation(innovation_id, db)
        
        if not innovation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"创新建议不存在: {innovation_id}"
            )
        
        return InnovationResponse(**innovation)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting innovation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取创新建议失败: {str(e)}"
        )


@router.get(
    "",
    response_model=InnovationListResponse,
    responses={
        500: {"model": ErrorResponse}
    },
    summary="获取创新建议列表",
    description="获取所有创新建议，可选按项目过滤"
)
def list_innovations(
    project_id: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    innovation_service: InnovationService = Depends(get_innovation_service)
):
    """
    List innovations, optionally filtered by project
    
    Args:
        project_id: Optional project ID to filter by
        limit: Maximum number of results
        offset: Offset for pagination
        db: Database session
        innovation_service: Innovation service instance
        
    Returns:
        InnovationListResponse with list of innovations
        
    Raises:
        HTTPException: If listing fails
    """
    try:
        result = innovation_service.list_innovations(
            project_id=project_id,
            db=db,
            limit=limit,
            offset=offset
        )
        
        return InnovationListResponse(**result)
        
    except Exception as e:
        logger.error(f"Error listing innovations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取创新建议列表失败: {str(e)}"
        )
