"""
History schemas for API request/response validation
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class HistoryBase(BaseModel):
    """Base history schema"""
    action_type: str = Field(..., description="操作类型（如：market_trends, competitor, consumer_insights, ingredient）")
    query: Optional[str] = Field(None, description="查询内容")
    result_id: Optional[str] = Field(None, description="关联的结果ID（分析、创新建议等）")
    result_data: Optional[str] = Field(None, description="完整的分析结果（JSON字符串）")


class HistoryCreate(HistoryBase):
    """Schema for creating history record"""
    pass


class HistoryResponse(HistoryBase):
    """Schema for history response"""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class HistoryListResponse(BaseModel):
    """Schema for history list response"""
    history: List[HistoryResponse]
    total: int
    
    class Config:
        from_attributes = True
