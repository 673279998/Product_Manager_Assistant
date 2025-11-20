"""
Export/Import schemas
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class AnalysisExport(BaseModel):
    """Analysis data for export"""
    id: str
    type: str
    query: str
    llm_provider: str
    search_results: Optional[str] = None
    analysis_result: str
    created_at: datetime


class InnovationExport(BaseModel):
    """Innovation data for export"""
    id: str
    title: str
    description: str
    features: Optional[str] = None
    rating: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime


class DocumentExport(BaseModel):
    """Document data for export"""
    id: str
    template_type: str
    title: str
    content: str
    created_at: datetime
    updated_at: datetime


class ProjectExport(BaseModel):
    """Complete project data for export"""
    id: str
    name: str
    category: Optional[str] = None
    target_market: Optional[str] = None
    description: Optional[str] = None
    status: str = "planning"
    created_at: datetime
    updated_at: datetime
    analyses: List[AnalysisExport] = []
    innovations: List[InnovationExport] = []
    documents: List[DocumentExport] = []


class ExportResponse(BaseModel):
    """Export response"""
    success: bool
    message: str
    data: Optional[ProjectExport] = None
    file_path: Optional[str] = None


class ExportAllResponse(BaseModel):
    """Export all response"""
    success: bool
    message: str
    file_path: str
    project_count: int


class ImportPreview(BaseModel):
    """Import data preview"""
    project_name: str
    project_id: str
    category: Optional[str] = None
    analyses_count: int
    innovations_count: int
    documents_count: int
    created_at: datetime


class ImportRequest(BaseModel):
    """Import request"""
    data: ProjectExport
    overwrite: bool = Field(default=False, description="Overwrite if project ID exists")


class ImportResponse(BaseModel):
    """Import response"""
    success: bool
    message: str
    project_id: Optional[str] = None
    preview: Optional[ImportPreview] = None


class ImportValidationError(BaseModel):
    """Import validation error"""
    field: str
    message: str


class ImportValidationResponse(BaseModel):
    """Import validation response"""
    valid: bool
    errors: List[ImportValidationError] = []
    preview: Optional[ImportPreview] = None
