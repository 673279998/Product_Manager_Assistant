# 文档生成服务 (Document Service)

## 概述

文档生成服务提供基于LLM的智能文档生成功能，支持多种文档模板和导出格式。

## 功能特性

### 1. 文档模板

系统提供三种预定义文档模板：

#### 产品简报 (product_brief)
- **用途**: 简洁的产品概述文档
- **必需字段**: product_name, category, target_market
- **包含内容**:
  - 产品概述
  - 市场定位
  - 目标消费者
  - 核心卖点
  - 产品特点
  - 竞争优势

#### 市场分析报告 (market_analysis)
- **用途**: 详细的市场分析文档
- **必需字段**: market_segment, analysis_focus
- **包含内容**:
  - 执行摘要
  - 市场概况
  - 市场规模与增长趋势
  - 消费者洞察
  - 竞争格局分析
  - 市场机会与威胁
  - 战略建议

#### 产品规格书 (product_spec)
- **用途**: 详细的产品技术规格文档
- **必需字段**: product_name, product_type
- **包含内容**:
  - 产品基本信息
  - 产品描述
  - 配方组成
  - 营养成分
  - 包装规格
  - 储存条件
  - 保质期
  - 质量标准
  - 生产工艺要点

### 2. 文档生成

使用LLM根据模板和用户提供的数据生成专业文档内容：

```python
from app.services import DocumentService
from app.schemas.document import DocumentGenerateRequest

# 生成产品简报
request = DocumentGenerateRequest(
    project_id="project-uuid",
    template_type="product_brief",
    title="健康零食产品简报",
    data={
        "product_name": "坚果能量棒",
        "category": "健康零食",
        "target_market": "年轻白领",
        "key_features": "高蛋白、低糖、便携"
    },
    llm_provider="openai"
)

document = await service.generate_document(request)
```

### 3. 文档导出

支持三种导出格式：

#### Markdown导出
- 纯文本格式，易于编辑和版本控制
- 包含文档标题和生成时间
- 保留原始Markdown格式

#### PDF导出
- 使用reportlab生成专业PDF文档
- 支持标题层级和段落格式
- 适合打印和正式分发

#### Word导出
- 使用python-docx生成.docx文件
- 支持标题、段落和格式化
- 便于进一步编辑

```python
# 导出为PDF
filepath = service.export_to_pdf(document)

# 导出为Word
filepath = service.export_to_docx(document)

# 导出为Markdown
filepath = service.export_to_markdown(document)
```

### 4. 文档管理

- 创建文档并保存到数据库
- 查询文档（按ID或项目）
- 更新文档内容
- 删除文档

## API端点

### GET /api/documents/templates
获取所有可用的文档模板

**响应示例**:
```json
[
  {
    "template_type": "product_brief",
    "name": "产品简报",
    "description": "简洁的产品概述文档，包含产品定位、目标市场和核心卖点",
    "required_fields": ["product_name", "category", "target_market"]
  }
]
```

### POST /api/documents/generate
生成新文档

**请求示例**:
```json
{
  "project_id": "project-uuid",
  "template_type": "product_brief",
  "title": "健康零食产品简报",
  "data": {
    "product_name": "坚果能量棒",
    "category": "健康零食",
    "target_market": "年轻白领"
  },
  "llm_provider": "openai"
}
```

**响应示例**:
```json
{
  "id": "doc-uuid",
  "project_id": "project-uuid",
  "template_type": "product_brief",
  "title": "健康零食产品简报",
  "content": "# 产品简报\n\n## 产品概述\n...",
  "created_at": "2025-11-20T10:00:00Z",
  "updated_at": "2025-11-20T10:00:00Z"
}
```

### GET /api/documents/{document_id}
获取文档详情

### GET /api/documents/project/{project_id}
获取项目的所有文档

### PUT /api/documents/{document_id}
更新文档

**请求示例**:
```json
{
  "title": "更新后的标题",
  "content": "更新后的内容"
}
```

### DELETE /api/documents/{document_id}
删除文档

### POST /api/documents/{document_id}/export
导出文档

**请求示例**:
```json
{
  "format": "pdf"
}
```

**响应示例**:
```json
{
  "file_path": "data/exports/健康零食产品简报_20251120_100000.pdf",
  "file_name": "健康零食产品简报_20251120_100000.pdf",
  "format": "pdf"
}
```

## 实现细节

### 模板系统

文档模板使用Python字符串格式化，支持：
- 必需字段验证
- 可选附加字段
- 自定义提示词模板

### LLM集成

- 使用配置的LLM提供商生成内容
- 专业的系统提示词确保输出质量
- 支持温度参数控制创造性

### 导出实现

#### PDF导出
- 使用reportlab的SimpleDocTemplate
- A4页面大小，2cm边距
- 简单的Markdown到PDF转换
- 支持标题层级（H1-H3）

#### Word导出
- 使用python-docx库
- 支持标题层级（H1-H4）
- 居中标题，斜体元信息
- 保留段落结构

#### Markdown导出
- 纯文本输出
- 添加文档元信息
- 保留原始格式

### 文件管理

- 所有导出文件保存到 `data/exports/` 目录
- 文件名包含时间戳避免冲突
- 自动创建输出目录

## 错误处理

### DocumentException
自定义异常类，用于文档服务相关错误：
- 未知模板类型
- 缺少必需字段
- LLM生成失败
- 导出依赖缺失

### API错误响应
- 400: 请求参数错误（模板类型、必需字段等）
- 404: 文档不存在
- 500: 服务器内部错误（LLM调用失败、文件系统错误等）

## 依赖项

```txt
python-docx>=1.0.0    # Word文档生成
reportlab>=4.0.0      # PDF文档生成
markdown>=3.5.0       # Markdown处理
```

## 使用示例

### 完整工作流程

```python
from app.services import DocumentService, LLMService
from app.schemas.document import DocumentGenerateRequest

# 1. 初始化服务
llm_service = LLMService(config.llm_providers)
doc_service = DocumentService(db, llm_service)

# 2. 查看可用模板
templates = doc_service.get_templates()

# 3. 生成文档
request = DocumentGenerateRequest(
    template_type="market_analysis",
    title="2025年健康零食市场分析",
    data={
        "market_segment": "健康零食",
        "analysis_focus": "年轻消费者趋势"
    }
)
document = await doc_service.generate_document(request)

# 4. 导出文档
pdf_path = doc_service.export_to_pdf(document)
docx_path = doc_service.export_to_docx(document)
md_path = doc_service.export_to_markdown(document)

# 5. 更新文档
updated = doc_service.update_document(
    document.id,
    content="更新后的内容"
)
```

## 扩展性

### 添加新模板

在 `DocumentService.TEMPLATES` 字典中添加新模板：

```python
TEMPLATES = {
    "new_template": {
        "name": "新模板名称",
        "description": "模板描述",
        "required_fields": ["field1", "field2"],
        "prompt_template": """提示词模板..."""
    }
}
```

### 自定义导出格式

继承 `DocumentService` 并添加新的导出方法：

```python
class CustomDocumentService(DocumentService):
    def export_to_html(self, document: Document) -> str:
        # 实现HTML导出
        pass
```

## 注意事项

1. **LLM配置**: 确保至少配置一个LLM提供商
2. **文件权限**: 确保 `data/exports/` 目录可写
3. **依赖安装**: PDF和Word导出需要安装相应的库
4. **内容长度**: 注意LLM的token限制
5. **文件清理**: 定期清理导出目录中的旧文件

## 性能考虑

- 文档生成是异步操作，避免阻塞
- 导出操作是同步的，大文档可能需要时间
- 考虑为频繁使用的模板添加缓存
- 大批量导出时考虑使用后台任务队列
