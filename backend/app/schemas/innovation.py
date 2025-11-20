"""
Pydantic schemas for innovation API
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class InnovationSuggestion(BaseModel):
    """Single innovation suggestion"""
    title: str = Field(..., description="创新产品标题")
    description: str = Field(..., description="详细描述")
    features: List[str] = Field(..., description="产品特点列表")
    target_audience: str = Field(..., description="目标人群")
    selling_points: List[str] = Field(..., description="卖点列表")
    challenges: List[str] = Field(..., description="潜在挑战列表")


class InnovationGenerateRequest(BaseModel):
    """Request for generating innovation suggestions"""
    category: str = Field(..., description="产品类别", example="饮料")
    target_market: str = Field(..., description="目标市场", example="健身人群")
    constraints: Optional[List[str]] = Field(default=[], description="约束条件", example=["低糖", "高蛋白"])
    llm_provider: str = Field(..., description="LLM提供商名称", example="openai")
    project_id: Optional[str] = Field(None, description="关联的项目ID")
    num_suggestions: int = Field(default=3, ge=3, le=10, description="生成建议数量")


class InnovationGenerateResponse(BaseModel):
    """Response for innovation generation"""
    suggestions: List[dict] = Field(..., description="创新建议列表")
    created_at: str = Field(..., description="创建时间")


class InnovationRateRequest(BaseModel):
    """Request for rating an innovation"""
    rating: int = Field(..., ge=1, le=5, description="评分 (1-5)")
    notes: Optional[str] = Field(None, description="备注")


class InnovationRateResponse(BaseModel):
    """Response for rating an innovation"""
    id: str = Field(..., description="创新建议ID")
    rating: int = Field(..., description="评分")
    notes: Optional[str] = Field(None, description="备注")
    updated_at: str = Field(..., description="更新时间")


class InnovationResponse(BaseModel):
    """Single innovation response"""
    id: str
    project_id: Optional[str]
    title: str
    description: str
    features: List[str]
    rating: Optional[int]
    notes: Optional[str]
    created_at: str


class InnovationListResponse(BaseModel):
    """List of innovations"""
    innovations: List[InnovationResponse]
    total: int
