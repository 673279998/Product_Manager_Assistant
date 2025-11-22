"""
Favorite schemas for API request/response validation
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class FavoriteFolderBase(BaseModel):
    """Base favorite folder schema"""
    name: str = Field(..., description="收藏夹名称")


class FavoriteFolderCreate(FavoriteFolderBase):
    """Schema for creating favorite folder"""
    pass


class FavoriteFolderResponse(FavoriteFolderBase):
    """Schema for favorite folder response"""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class FavoriteFolderListResponse(BaseModel):
    """Schema for favorite folder list response"""
    folders: List[FavoriteFolderResponse]
    total: int
    
    class Config:
        from_attributes = True


class FavoriteBase(BaseModel):
    """Base favorite schema"""
    item_type: str = Field(..., description="收藏项类型（如：analysis, innovation, document）")
    item_id: str = Field(..., description="收藏项ID")
    title: str = Field(..., description="收藏项标题")
    folder_id: Optional[str] = Field(None, description="所属收藏夹ID")
    item_data: Optional[str] = Field(None, description="完整的收藏项数据（JSON字符串）")


class FavoriteCreate(FavoriteBase):
    """Schema for creating favorite"""
    pass


class FavoriteResponse(FavoriteBase):
    """Schema for favorite response"""
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class FavoriteListResponse(BaseModel):
    """Schema for favorite list response"""
    favorites: List[FavoriteResponse]
    total: int
    
    class Config:
        from_attributes = True


class FavoriteDeleteResponse(BaseModel):
    """Schema for favorite delete response"""
    success: bool
    message: str
    deleted_id: str
