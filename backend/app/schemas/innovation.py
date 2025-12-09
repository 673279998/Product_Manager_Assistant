"""
Pydantic schemas for innovation API
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class InnovationGenerateRequest(BaseModel):
    """Request for generating innovation suggestions"""
    product_category: str = Field(..., description="产品类别")
    target_market: str = Field(..., description="目标市场")
    innovation_type: str = Field(..., description="创新类型 (disruptive/incremental/etc)")
    constraints: List[str] = Field(default=[], description="约束条件")
    inspiration_sources: List[str] = Field(default=[], description="灵感来源")
    innovation_depth: str = Field(default="standard", description="创新深度")
    llm_provider: str = Field(..., description="LLM提供商")
    user_id: Optional[str] = Field(None, description="用户ID")

class InnovationGenerateResponse(BaseModel):
    """Response for innovation generation"""
    success: bool = Field(True, description="是否成功")
    innovation_id: Optional[str] = Field(None, description="创新ID")
    title: Optional[str] = Field(None, description="创新标题")
    description: Optional[str] = Field(None, description="详细描述")
    features: List[str] = Field(default=[], description="功能特性")
    market_potential: Optional[str] = Field(None, description="市场潜力分析")
    feasibility_score: Optional[float] = Field(None, description="可行性评分")
    innovation_score: Optional[float] = Field(None, description="创新性评分")
    target_audience: Optional[str] = Field(None, description="目标受众")
    estimated_timeline: Optional[str] = Field(None, description="预估时间线")
    required_resources: List[str] = Field(default=[], description="所需资源")
    competitive_advantages: List[str] = Field(default=[], description="竞争优势")
    next_steps: List[str] = Field(default=[], description="下一步建议")
    supporting_data: Dict[str, Any] = Field(default={}, description="支持数据")

class InnovationRateRequest(BaseModel):
    """Request for rating an innovation"""
    innovation_id: str = Field(..., description="创新ID")
    innovation_content: Dict[str, Any] = Field(..., description="创新内容")
    evaluation_criteria: List[str] = Field(default=[], description="评估标准")
    market_context: Optional[str] = Field(None, description="市场背景")

class InnovationRateResponse(BaseModel):
    """Response for rating an innovation"""
    innovation_id: str = Field(..., description="创新ID")
    rating_score: float = Field(..., description="综合评分")
    detailed_ratings: Dict[str, float] = Field(..., description="详细评分")
    analysis: str = Field(..., description="分析评价")
    suggestions: List[str] = Field(default=[], description="改进建议")

class InnovationResponse(BaseModel):
    """Single innovation response"""
    id: str
    title: str
    description: str
    features: List[str]
    created_at: str

class InnovationListResponse(BaseModel):
    """List of innovations"""
    innovations: List[InnovationResponse]
    total: int
