"""
Project schemas for API request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProjectBase(BaseModel):
    """Base project schema with common fields"""
    name: str = Field(..., min_length=1, max_length=200, description="项目名称")
    category: Optional[str] = Field(None, max_length=100, description="产品类别")
    target_market: Optional[str] = Field(None, max_length=200, description="目标市场")
    description: Optional[str] = Field(None, description="项目描述")
    status: Optional[str] = Field("planning", description="项目状态")


class ProjectCreate(ProjectBase):
    """Schema for creating a new project"""
    pass


class ProjectUpdate(BaseModel):
    """Schema for updating an existing project (all fields optional)"""
    name: Optional[str] = Field(None, min_length=1, max_length=200, description="项目名称")
    category: Optional[str] = Field(None, max_length=100, description="产品类别")
    target_market: Optional[str] = Field(None, max_length=200, description="目标市场")
    description: Optional[str] = Field(None, description="项目描述")
    status: Optional[str] = Field(None, description="项目状态")


class ProjectResponse(ProjectBase):
    """Schema for project response"""
    id: str = Field(..., description="项目ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """Schema for list of projects response"""
    projects: list[ProjectResponse] = Field(..., description="项目列表")
    total: int = Field(..., description="项目总数")


class ProjectDeleteResponse(BaseModel):
    """Schema for project deletion response"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    deleted_id: str = Field(..., description="已删除的项目ID")
