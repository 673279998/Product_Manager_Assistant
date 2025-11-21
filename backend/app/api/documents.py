"""
Document management API routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..models.database import get_db
from ..schemas.document import (
    DocumentTemplateInfo,
    DocumentGenerateRequest,
    DocumentUpdateRequest,
    DocumentExportRequest,
    DocumentResponse,
    DocumentExportResponse
)
from ..services.document_service import DocumentService, DocumentException
from ..services.llm_service import LLMService
from ..services.config_service import get_config_service, ConfigService


router = APIRouter(prefix="/api/documents", tags=["documents"])


def get_document_service(
    db: Session = Depends(get_db),
    config_service: ConfigService = Depends(get_config_service)
) -> DocumentService:
    """获取文档服务实例"""
    try:
        config = config_service.get_config()
        llm_providers = config.get("llm_providers", {})
    except Exception as e:
        import logging
        logging.error(f"Error getting config for document service: {e}")
        llm_providers = {}
    llm_service = LLMService(llm_providers)
    return DocumentService(db, llm_service)


@router.get("/templates", response_model=List[DocumentTemplateInfo])
async def get_templates(
    service: DocumentService = Depends(get_document_service)
):
    """
    获取所有可用的文档模板
    
    返回所有支持的文档模板列表，包括模板类型、名称、描述和必需字段
    """
    return service.get_templates()


@router.post("/generate", response_model=DocumentResponse)
async def generate_document(
    request: DocumentGenerateRequest,
    service: DocumentService = Depends(get_document_service)
):
    """
    生成文档
    
    基于指定的模板和数据，使用LLM生成文档内容
    """
    try:
        document = await service.generate_document(request)
        return document
    except DocumentException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文档生成失败: {str(e)}"
        )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service)
):
    """获取文档详情"""
    document = service.get_document(document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )
    return document


@router.get("/project/{project_id}", response_model=List[DocumentResponse])
async def get_project_documents(
    project_id: str,
    service: DocumentService = Depends(get_document_service)
):
    """获取项目的所有文档"""
    documents = service.get_documents_by_project(project_id)
    return documents


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: str,
    request: DocumentUpdateRequest,
    service: DocumentService = Depends(get_document_service)
):
    """更新文档"""
    document = service.update_document(
        document_id,
        title=request.title,
        content=request.content
    )
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service)
):
    """删除文档"""
    success = service.delete_document(document_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )
    return {"message": "文档已删除"}


@router.post("/{document_id}/export", response_model=DocumentExportResponse)
async def export_document(
    document_id: str,
    request: DocumentExportRequest,
    service: DocumentService = Depends(get_document_service)
):
    """
    导出文档
    
    支持导出为Markdown、PDF或Word格式
    """
    document = service.get_document(document_id)
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )
    
    try:
        if request.format == "markdown":
            filepath = service.export_to_markdown(document)
        elif request.format == "pdf":
            filepath = service.export_to_pdf(document)
        elif request.format == "docx":
            filepath = service.export_to_docx(document)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的导出格式: {request.format}"
            )
        
        import os
        filename = os.path.basename(filepath)
        
        return DocumentExportResponse(
            file_path=filepath,
            file_name=filename,
            format=request.format
        )
    except DocumentException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文档导出失败: {str(e)}"
        )
