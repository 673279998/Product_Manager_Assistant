"""
Document schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


class DocumentTemplateInfo(BaseModel):
    """文档模板信息"""
    template_type: str
    name: str
    description: str
    required_fields: list[str]
    optional_fields: list[str] = []
    langchain_features: list[str] = []


class DocumentGenerateRequest(BaseModel):
    """文档生成请求"""
    project_id: Optional[str] = None
    template_type: Literal[
        "product_brief", 
        "market_analysis", 
        "product_specification",
        "innovation_proposal",
        "consumer_insights",
        "competitive_analysis"
    ]
    title: str
    data: dict = Field(default_factory=dict, description="模板数据")
    llm_provider: str = "openai"


class DocumentUpdateRequest(BaseModel):
    """文档更新请求"""
    title: Optional[str] = None
    content: Optional[str] = None


class DocumentExportRequest(BaseModel):
    """文档导出请求"""
    format: Literal["markdown", "pdf", "docx"]


class DocumentResponse(BaseModel):
    """文档响应"""
    id: str
    project_id: Optional[str]
    template_type: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class DocumentExportResponse(BaseModel):
    """文档导出响应"""
    file_path: str
    file_name: str
    format: str
