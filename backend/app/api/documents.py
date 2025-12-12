"""
Document management API routes - LangChain Enhanced
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging
import asyncio
import json
from io import BytesIO

from ..models.database import get_db
from ..schemas.document import (
    DocumentTemplateInfo,
    DocumentGenerateRequest,
    DocumentUpdateRequest,
    DocumentExportRequest,
    DocumentResponse,
    DocumentExportResponse
)
from ..services.langchain_integration_service import get_langchain_integration_service
from ..services.langchain_analysis_service import LangChainAnalysisService
from ..services.history_service import HistoryService
from ..schemas.history import HistoryCreate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/documents", tags=["documents"])

# Timeout for document operations (300 seconds for complex generation)
DOCUMENT_TIMEOUT = 300


def _get_document_service(
    db: Session = Depends(get_db)
) -> LangChainAnalysisService:
    """
    Get LangChain document service instance
    
    Args:
        db: Database session
        
    Returns:
        LangChainAnalysisService instance for document operations
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if not integration_service.initialized:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="LangChain services not initialized"
            )
        
        return integration_service.analysis_service
        
    except Exception as e:
        logger.error(f"Failed to initialize document service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service initialization failed: {str(e)}"
        )


async def _save_document_history(
    db: Session,
    user_id: str,
    action: str,
    request_data: dict,
    response_data: dict
):
    """
    Save document operation to history
    
    Args:
        db: Database session
        user_id: User identifier
        action: Document action type
        request_data: Request parameters
        response_data: Document results
    """
    try:
        history_service = HistoryService(db)
        history_record = HistoryCreate(
            action_type=f"document_{action}",
            query=json.dumps(request_data, ensure_ascii=False),
            result_id=response_data.get("document_id") if isinstance(response_data, dict) else None,
            result_data=json.dumps(response_data, ensure_ascii=False)
        )
        history_service.create_history_record(history_record)
    except Exception as e:
        logger.error(f"Failed to save document history: {e}")
        # Don't fail the document operation if history saving fails


@router.get("/templates", response_model=List[DocumentTemplateInfo])
async def get_templates():
    """
    获取所有可用的文档模板 - LangChain Enhanced
    
    返回所有支持的文档模板列表，包括模板类型、名称、描述和必需字段
    现在包含LangChain智能文档生成功能
    """
    return [
        DocumentTemplateInfo(
            template_type="product_brief",
            name="产品简报",
            description="基于LangChain智能分析的产品开发简报",
            required_fields=["product_name", "category", "target_market"],
            optional_fields=["innovation_features", "competitive_analysis", "market_research"],
            langchain_features=["智能内容生成", "结构化输出", "自动数据分析"]
        ),
        DocumentTemplateInfo(
            template_type="market_analysis",
            name="市场分析报告",
            description="使用LangChain Agent生成的深度市场分析报告",
            required_fields=["product_category", "target_market"],
            optional_fields=["competitor_data", "consumer_insights", "trend_analysis"],
            langchain_features=["Agent驱动分析", "多源数据整合", "智能洞察生成"]
        ),
        DocumentTemplateInfo(
            template_type="product_specification",
            name="产品规格书",
            description="基于LangChain结构化输出的专业产品规格文档",
            required_fields=["product_name", "category", "features"],
            optional_fields=["technical_specs", "quality_standards", "regulatory_info"],
            langchain_features=["结构化输出", "技术文档生成", "标准合规检查"]
        ),
        DocumentTemplateInfo(
            template_type="innovation_proposal",
            name="创新提案",
            description="使用LangChain Chain生成的创新项目提案",
            required_fields=["project_title", "innovation_type", "objectives"],
            optional_fields=["background", "methodology", "expected_outcomes", "timeline"],
            langchain_features=["链式处理", "逻辑推理", "项目规划"]
        ),
        DocumentTemplateInfo(
            template_type="consumer_insights",
            name="消费者洞察报告",
            description="基于LangChain搜索和分析的消费者洞察报告",
            required_fields=["target_audience", "product_category"],
            optional_fields=["research_methodology", "findings", "recommendations"],
            langchain_features=["智能搜索", "数据聚合", "洞察提取"]
        ),
        DocumentTemplateInfo(
            template_type="competitive_analysis",
            name="竞争分析报告",
            description="使用LangChain工具集成的综合竞争分析",
            required_fields=["competitors", "product_category"],
            optional_fields=["market_positioning", "swot_analysis", "strategic_recommendations"],
            langchain_features=["工具集成", "SWOT分析", "策略生成"]
        )
    ]


@router.post("/generate", response_model=DocumentResponse)
async def generate_document(
    request: DocumentGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    生成文档 - LangChain Enhanced
    
    使用LangChain的智能Agent和Chain生成高质量的专业文档
    """
    try:
        document_service = _get_document_service(db)
        
        # Convert request to dict for history saving
        request_data = request.dict()
        
        # Generate document using LangChain
        result = await asyncio.wait_for(
            document_service.generate_document(
                template_type=request.template_type,
                data=request.data,
                llm_provider=request.llm_provider
            ),
            timeout=DOCUMENT_TIMEOUT
        )
        
        # Save to history
        await _save_document_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            action="generate",
            request_data=request_data,
            response_data=result
        )
        
        # Convert to response format
        return DocumentResponse(
            success=True,
            document_id=result.get("document_id"),
            project_id=request.project_id,
            template_type=request.template_type,
            title=result.get("title"),
            content=result.get("content"),
            format=result.get("format", "markdown"),
            created_at=result.get("created_at"),
            metadata=result.get("metadata", {}),
            word_count=result.get("word_count"),
            sections=result.get("sections", [])
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Document generation timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Document generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document generation failed: {str(e)}"
        )


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: str,
    request: DocumentUpdateRequest,
    db: Session = Depends(get_db)
):
    """
    更新文档 - LangChain Enhanced
    
    使用LangChain智能更新和优化文档内容
    """
    try:
        document_service = _get_document_service(db)
        
        # Convert request to dict for history saving
        request_data = request.dict()
        request_data["document_id"] = document_id
        
        # Update document using LangChain
        result = await asyncio.wait_for(
            document_service.update_document(
                document_id=document_id,
                updates=request.updates,
                optimization_type=request.optimization_type,
                preserve_structure=request.preserve_structure
            ),
            timeout=DOCUMENT_TIMEOUT
        )
        
        # Save to history
        await _save_document_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            action="update",
            request_data=request_data,
            response_data=result
        )
        
        # Convert to response format
        return DocumentResponse(
            success=True,
            document_id=document_id,
            template_type=result.get("template_type"),
            title=result.get("title"),
            content=result.get("content"),
            format=result.get("format"),
            created_at=result.get("created_at"),
            updated_at=result.get("updated_at"),
            metadata=result.get("metadata", {}),
            word_count=result.get("word_count"),
            sections=result.get("sections", []),
            changes_summary=result.get("changes_summary")
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Document update timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Document update failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document update failed: {str(e)}"
        )


@router.post("/{document_id}/export", response_model=DocumentExportResponse)
async def export_document(
    document_id: str,
    request: DocumentExportRequest,
    db: Session = Depends(get_db)
):
    """
    导出文档 - LangChain Enhanced
    
    使用LangChain智能格式转换和导出
    """
    try:
        document_service = _get_document_service(db)
        
        # Export document using LangChain
        result = await asyncio.wait_for(
            document_service.export_document(
                document_id=document_id,
                export_format=request.export_format,
                options=request.options
            ),
            timeout=DOCUMENT_TIMEOUT
        )
        
        # Save to history
        await _save_document_history(
            db=db,
            user_id=getattr(request, 'user_id', 'anonymous'),
            action="export",
            request_data={"document_id": document_id, **request.dict()},
            response_data={"export_format": request.export_format, "file_size": len(result)}
        )
        
        # Return export response
        return DocumentExportResponse(
            success=True,
            document_id=document_id,
            export_format=request.export_format,
            file_size=len(result),
            download_url=f"/api/documents/{document_id}/download/{request.export_format}",
            created_at=result.get("created_at")
        )
        
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Document export timed out. Please try again."
        )
    except Exception as e:
        logger.error(f"Document export failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document export failed: {str(e)}"
        )


@router.get("/{document_id}/download/{export_format}")
async def download_document(
    document_id: str,
    export_format: str,
    db: Session = Depends(get_db)
):
    """
    下载导出的文档文件
    
    Args:
        document_id: 文档ID
        export_format: 导出格式
        db: 数据库会话
        
    Returns:
        文件流
    """
    try:
        document_service = _get_document_service(db)
        
        # Get document content
        result = await document_service.get_document_content(document_id, export_format)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Determine content type
        content_types = {
            "pdf": "application/pdf",
            "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "txt": "text/plain",
            "markdown": "text/markdown"
        }
        
        content_type = content_types.get(export_format, "application/octet-stream")
        
        from fastapi.responses import StreamingResponse
        from io import BytesIO
        
        # Create file stream
        file_stream = BytesIO(result.encode('utf-8') if isinstance(result, str) else result)
        
        return StreamingResponse(
            BytesIO(file_stream.read()),
            media_type=content_type,
            headers={
                "Content-Disposition": f"attachment; filename=document_{document_id}.{export_format}"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document download failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document download failed: {str(e)}"
        )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    获取文档详情 - LangChain Enhanced
    
    Args:
        document_id: 文档ID
        db: 数据库会话
        
    Returns:
        DocumentResponse: 文档详情
    """
    try:
        document_service = _get_document_service(db)
        
        # Get document details using LangChain
        result = await document_service.get_document_details(document_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Convert to response format
        return DocumentResponse(
            success=True,
            document_id=document_id,
            template_type=result.get("template_type"),
            title=result.get("title"),
            content=result.get("content"),
            format=result.get("format"),
            created_at=result.get("created_at"),
            updated_at=result.get("updated_at"),
            metadata=result.get("metadata", {}),
            word_count=result.get("word_count"),
            sections=result.get("sections", [])
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get document: {str(e)}"
        )


@router.get("/formats/supported-formats")
async def get_supported_formats():
    """
    获取支持的文档格式
    
    Returns:
        支持的输入和输出格式
    """
    return {
        "input_formats": [
            {
                "format": "markdown",
                "name": "Markdown",
                "description": "支持标准Markdown语法",
                "langchain_features": ["结构化解析", "格式转换", "内容提取"]
            },
            {
                "format": "json",
                "name": "JSON",
                "description": "结构化数据格式",
                "langchain_features": ["结构化输出", "类型验证", "数据转换"]
            },
            {
                "format": "text",
                "name": "Plain Text",
                "description": "纯文本格式",
                "langchain_features": ["自然语言处理", "内容分析", "格式化"]
            }
        ],
        "output_formats": [
            {
                "format": "pdf",
                "name": "PDF",
                "description": "便携式文档格式",
                "langchain_features": ["专业排版", "格式保持", "可打印性"]
            },
            {
                "format": "docx",
                "name": "Word文档",
                "description": "Microsoft Word格式",
                "langchain_features": ["可编辑格式", "样式保持", "协作友好"]
            },
            {
                "format": "markdown",
                "name": "Markdown",
                "description": "轻量级标记语言",
                "langchain_features": ["版本控制", "易编辑", "平台兼容"]
            },
            {
                "format": "html",
                "name": "HTML",
                "description": "网页格式",
                "langchain_features": ["网页展示", "交互性", "样式丰富"]
            }
        ],
        "langchain_capabilities": [
            "智能格式转换",
            "结构化内容生成",
            "自动排版优化",
            "内容质量提升",
            "多格式批量导出"
        ]
    }


@router.get("/status")
async def get_document_status():
    """
    获取文档服务状态
    
    Returns:
        文档服务状态和能力
    """
    try:
        integration_service = get_langchain_integration_service()
        
        if integration_service.initialized:
            return {
                "status": "active",
                "service_type": "langchain_enhanced",
                "features": {
                    "intelligent_generation": True,
                    "structured_output": True,
                    "format_conversion": True,
                    "content_optimization": True,
                    "template_system": True
                },
                "supported_templates": [
                    "product_brief", "market_analysis", "product_specification",
                    "innovation_proposal", "consumer_insights", "competitive_analysis"
                ],
                "output_formats": ["pdf", "docx", "markdown", "html"],
                "langchain_tools": [
                    "文档生成链",
                    "结构化输出",
                    "格式转换器",
                    "内容优化器"
                ]
            }
        else:
            return {
                "status": "inactive",
                "service_type": "langchain_enhanced",
                "message": "LangChain services not initialized. Check configuration."
            }
            
    except Exception as e:
        logger.error(f"Failed to get document status: {e}")
        return {
            "status": "error",
            "message": f"Failed to get status: {str(e)}"
        }