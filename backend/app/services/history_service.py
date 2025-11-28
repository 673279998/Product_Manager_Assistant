"""
History service for managing search and analysis history
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from ..models.history import History
from ..schemas.history import HistoryCreate

logger = logging.getLogger(__name__)


class HistoryException(Exception):
    """History service exception"""
    pass


class HistoryService:
    """Service for managing history records"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_history_record(self, history_data: HistoryCreate) -> History:
        """
        创建历史记录
        
        Args:
            history_data: 历史记录数据
            
        Returns:
            创建的历史记录
        """
        try:
            history = History(
                action_type=history_data.action_type,
                query=history_data.query,
                result_id=history_data.result_id,
                result_data=history_data.result_data
            )
            
            self.db.add(history)
            self.db.commit()
            self.db.refresh(history)
            
            logger.info(f"Created history record: {history.id}")
            return history
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating history record: {e}")
            raise
    
    def get_all_history(
        self,
        action_type: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[History]:
        """
        获取所有历史记录（按时间倒序）
        
        Args:
            action_type: 可选的操作类型过滤
            limit: 可选的结果数量限制
            
        Returns:
            历史记录列表
        """
        try:
            query = self.db.query(History)
            
            # 按操作类型过滤
            if action_type:
                query = query.filter(History.action_type == action_type)
            
            # 按时间倒序排列
            query = query.order_by(History.created_at.desc())
            
            # 限制结果数量
            if limit:
                query = query.limit(limit)
            
            return query.all()
            
        except Exception as e:
            logger.error(f"Error getting history: {e}")
            raise
    
    def search_history(self, search_query: str) -> List[History]:
        """
        搜索历史记录
        
        Args:
            search_query: 搜索关键词
            
        Returns:
            匹配的历史记录列表
        """
        try:
            return self.db.query(History).filter(
                History.query.like(f"%{search_query}%")
            ).order_by(History.created_at.desc()).all()
            
        except Exception as e:
            logger.error(f"Error searching history: {e}")
            raise
    
    def get_history_by_id(self, history_id: str) -> Optional[History]:
        """
        根据ID获取历史记录
        
        Args:
            history_id: 历史记录ID
            
        Returns:
            历史记录或None
        """
        try:
            return self.db.query(History).filter(History.id == history_id).first()
        except Exception as e:
            logger.error(f"Error getting history by id: {e}")
            raise
    
    def delete_history(self, history_id: str) -> bool:
        """
        删除历史记录
        
        Args:
            history_id: 历史记录ID
            
        Returns:
            是否删除成功
        """
        try:
            history = self.get_history_by_id(history_id)
            if not history:
                return False
            
            self.db.delete(history)
            self.db.commit()
            
            logger.info(f"Deleted history record: {history_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting history: {e}")
            raise
