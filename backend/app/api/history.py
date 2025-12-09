"""
History API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
import logging

from ..schemas.history import (
    HistoryCreate,
    HistoryResponse,
    HistoryListResponse,
)
from ..services.history_service import HistoryService
from ..models import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=HistoryListResponse)
async def get_history(
    action_type: Optional[str] = Query(None, description="按操作类型过滤"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    limit: Optional[int] = Query(None, description="限制结果数量"),
    db: Session = Depends(get_db)
):
    """
    获取历史记录
    
    支持按操作类型过滤、关键词搜索和结果数量限制。
    结果按时间倒序排列。
    
    Args:
        action_type: 可选的操作类型过滤
        search: 可选的搜索关键词
        limit: 可选的结果数量限制
        
    Returns:
        历史记录列表
    """
    try:
        service = HistoryService(db)
        
        # 如果提供了搜索关键词，使用搜索功能
        if search:
            history_records = service.search_history(search)
        else:
            history_records = service.get_all_history(
                action_type=action_type,
                limit=limit
            )
        
        return HistoryListResponse(
            history=[HistoryResponse.model_validate(h) for h in history_records],
            total=len(history_records)
        )
        
    except Exception as e:
        import traceback
        logger.error(f"Error getting history: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get history: {str(e)}"
        )


@router.post("", response_model=HistoryResponse, status_code=status.HTTP_201_CREATED)
async def create_history_record(
    history: HistoryCreate,
    db: Session = Depends(get_db)
):
    """
    创建历史记录
    
    通常由系统自动调用，记录用户的搜索和分析操作。
    
    Args:
        history: 历史记录数据
        
    Returns:
        创建的历史记录
    """
    try:
        service = HistoryService(db)
        new_history = service.create_history_record(history)
        
        return HistoryResponse.model_validate(new_history)
        
    except Exception as e:
        logger.error(f"Error creating history record: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create history record: {str(e)}"
        )


@router.delete("/{history_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_history_record(
    history_id: str,
    db: Session = Depends(get_db)
):
    """
    删除历史记录
    
    Args:
        history_id: 历史记录ID
        
    Returns:
        无内容（204）
    """
    try:
        service = HistoryService(db)
        deleted = service.delete_history(history_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"History record with id '{history_id}' not found"
            )
        
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting history record {history_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete history record: {str(e)}"
        )
