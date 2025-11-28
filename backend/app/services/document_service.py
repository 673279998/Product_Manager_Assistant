"""
Document generation and export service
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from ..models.document import Document
from ..schemas.document import DocumentGenerateRequest, DocumentTemplateInfo
from .langchain_llm_service import LangChainLLMService
import os
import markdown
from datetime import datetime


class DocumentException(Exception):
    """文档服务异常"""
    pass


class DocumentService:
    """文档生成和导出服务"""
    
    # 文档模板定义
    TEMPLATES = {
        "product_brief": {
            "name": "产品简报",
            "description": "简洁的产品概述文档，包含产品定位、目标市场和核心卖点",
            "required_fields": ["product_name", "category", "target_market"],
            "prompt_template": """请基于以下信息生成一份产品简报：

产品名称：{product_name}
产品类别：{category}
目标市场：{target_market}
{additional_info}

请生成一份专业的产品简报，包含以下部分：
1. 产品概述
2. 市场定位
3. 目标消费者
4. 核心卖点
5. 产品特点
6. 竞争优势

使用Markdown格式，结构清晰，内容专业。"""
        },
        "market_analysis": {
            "name": "市场分析报告",
            "description": "详细的市场分析文档，包含市场趋势、竞争格局和机会分析",
            "required_fields": ["market_segment", "analysis_focus"],
            "prompt_template": """请基于以下信息生成一份市场分析报告：

市场细分：{market_segment}
分析重点：{analysis_focus}
{additional_info}

请生成一份专业的市场分析报告，包含以下部分：
1. 执行摘要
2. 市场概况
3. 市场规模与增长趋势
4. 消费者洞察
5. 竞争格局分析
6. 市场机会与威胁
7. 战略建议

使用Markdown格式，包含数据分析和专业见解。"""
        },
        "product_spec": {
            "name": "产品规格书",
            "description": "详细的产品技术规格文档，包含配方、工艺和质量标准",
            "required_fields": ["product_name", "product_type"],
            "prompt_template": """请基于以下信息生成一份产品规格书：

产品名称：{product_name}
产品类型：{product_type}
{additional_info}

请生成一份专业的产品规格书，包含以下部分：
1. 产品基本信息
2. 产品描述
3. 配方组成（如适用）
4. 营养成分（如适用）
5. 包装规格
6. 储存条件
7. 保质期
8. 质量标准
9. 生产工艺要点

使用Markdown格式，内容详细准确。"""
        }
    }
    
    def __init__(self, db: Session, llm_service: LangChainLLMService):
        self.db = db
        self.llm_service = llm_service
    
    def get_templates(self) -> List[DocumentTemplateInfo]:
        """获取所有文档模板信息"""
        templates = []
        for template_type, template_info in self.TEMPLATES.items():
            templates.append(DocumentTemplateInfo(
                template_type=template_type,
                name=template_info["name"],
                description=template_info["description"],
                required_fields=template_info["required_fields"]
            ))
        return templates
    
    async def generate_document(
        self,
        request: DocumentGenerateRequest
    ) -> Document:
        """生成文档"""
        # 验证模板类型
        if request.template_type not in self.TEMPLATES:
            raise DocumentException(f"未知的模板类型: {request.template_type}")
        
        template = self.TEMPLATES[request.template_type]
        
        # 验证必需字段
        missing_fields = [
            field for field in template["required_fields"]
            if field not in request.data
        ]
        if missing_fields:
            raise DocumentException(
                f"缺少必需字段: {', '.join(missing_fields)}"
            )
        
        # 构建提示词
        prompt = self._build_prompt(request.template_type, request.data)
        
        # 调用LLM生成内容
        try:
            content = await self.llm_service.generate(
                prompt=prompt,
                provider_name=request.llm_provider,
                system_prompt="你是一位专业的食品行业产品经理和技术文档撰写专家。请生成专业、准确、结构清晰的文档内容。",
                temperature=0.7
            )
        except Exception as e:
            raise DocumentException(f"文档生成失败: {str(e)}")
        
        # 保存到数据库
        document = Document(
            project_id=request.project_id,
            template_type=request.template_type,
            title=request.title,
            content=content
        )
        
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    def _build_prompt(self, template_type: str, data: dict) -> str:
        """构建LLM提示词"""
        template = self.TEMPLATES[template_type]
        prompt_template = template["prompt_template"]
        
        # 准备模板变量
        template_vars = {}
        for field in template["required_fields"]:
            template_vars[field] = data.get(field, "")
        
        # 添加额外信息
        additional_fields = {
            k: v for k, v in data.items()
            if k not in template["required_fields"]
        }
        if additional_fields:
            additional_info = "\n".join([
                f"{k}: {v}" for k, v in additional_fields.items()
            ])
            template_vars["additional_info"] = f"\n附加信息：\n{additional_info}"
        else:
            template_vars["additional_info"] = ""
        
        return prompt_template.format(**template_vars)
    
    def get_document(self, document_id: str) -> Optional[Document]:
        """获取文档"""
        return self.db.query(Document).filter(
            Document.id == document_id
        ).first()
    
    def get_documents_by_project(
        self,
        project_id: str
    ) -> List[Document]:
        """获取项目的所有文档"""
        return self.db.query(Document).filter(
            Document.project_id == project_id
        ).order_by(Document.created_at.desc()).all()
    
    def update_document(
        self,
        document_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None
    ) -> Optional[Document]:
        """更新文档"""
        document = self.get_document(document_id)
        if not document:
            return None
        
        if title is not None:
            document.title = title
        if content is not None:
            document.content = content
        
        document.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(document)
        
        return document
    
    def delete_document(self, document_id: str) -> bool:
        """删除文档"""
        document = self.get_document(document_id)
        if not document:
            return False
        
        self.db.delete(document)
        self.db.commit()
        return True
    
    def export_to_markdown(
        self,
        document: Document,
        output_dir: str = "data/exports"
    ) -> str:
        """导出为Markdown文件"""
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{document.title}_{timestamp}.md"
        filepath = os.path.join(output_dir, filename)
        
        # 写入文件
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# {document.title}\n\n")
            f.write(f"生成时间: {document.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")
            f.write(document.content)
        
        return filepath
    
    def export_to_pdf(
        self,
        document: Document,
        output_dir: str = "data/exports"
    ) -> str:
        """导出为PDF文件"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
        except ImportError:
            raise DocumentException(
                "PDF导出需要安装reportlab: pip install reportlab"
            )
        
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{document.title}_{timestamp}.pdf"
        filepath = os.path.join(output_dir, filename)
        
        # 创建PDF文档
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        # 准备内容
        story = []
        styles = getSampleStyleSheet()
        
        # 标题
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
        )
        story.append(Paragraph(document.title, title_style))
        story.append(Spacer(1, 12))
        
        # 元信息
        meta_text = f"生成时间: {document.created_at.strftime('%Y-%m-%d %H:%M:%S')}"
        story.append(Paragraph(meta_text, styles['Normal']))
        story.append(Spacer(1, 20))
        
        # 内容 - 简单处理Markdown
        content_lines = document.content.split('\n')
        for line in content_lines:
            if line.strip():
                # 简单的Markdown处理
                if line.startswith('# '):
                    story.append(Paragraph(line[2:], styles['Heading1']))
                elif line.startswith('## '):
                    story.append(Paragraph(line[3:], styles['Heading2']))
                elif line.startswith('### '):
                    story.append(Paragraph(line[4:], styles['Heading3']))
                else:
                    story.append(Paragraph(line, styles['Normal']))
                story.append(Spacer(1, 6))
        
        # 生成PDF
        doc.build(story)
        
        return filepath
    
    def export_to_docx(
        self,
        document: Document,
        output_dir: str = "data/exports"
    ) -> str:
        """导出为Word文件"""
        try:
            from docx import Document as DocxDocument
            from docx.shared import Pt, Inches
            from docx.enum.text import WD_ALIGN_PARAGRAPH
        except ImportError:
            raise DocumentException(
                "Word导出需要安装python-docx: pip install python-docx"
            )
        
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{document.title}_{timestamp}.docx"
        filepath = os.path.join(output_dir, filename)
        
        # 创建Word文档
        doc = DocxDocument()
        
        # 添加标题
        title = doc.add_heading(document.title, 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 添加元信息
        meta_para = doc.add_paragraph()
        meta_para.add_run(
            f"生成时间: {document.created_at.strftime('%Y-%m-%d %H:%M:%S')}"
        ).italic = True
        
        doc.add_paragraph()  # 空行
        
        # 添加内容 - 简单处理Markdown
        content_lines = document.content.split('\n')
        for line in content_lines:
            if line.strip():
                # 简单的Markdown处理
                if line.startswith('# '):
                    doc.add_heading(line[2:], level=1)
                elif line.startswith('## '):
                    doc.add_heading(line[3:], level=2)
                elif line.startswith('### '):
                    doc.add_heading(line[4:], level=3)
                elif line.startswith('#### '):
                    doc.add_heading(line[5:], level=4)
                else:
                    doc.add_paragraph(line)
        
        # 保存文档
        doc.save(filepath)
        
        return filepath
