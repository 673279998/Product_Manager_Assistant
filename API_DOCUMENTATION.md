# API 文档

食品产品经理助手 REST API 完整文档

## 基础信息

- **Base URL**: `http://localhost:8000`
- **API版本**: v1
- **数据格式**: JSON
- **字符编码**: UTF-8

## 认证

本应用为本地运行应用，API不需要认证。所有请求直接访问即可。

## 通用响应格式

### 成功响应
```json
{
  "success": true,
  "data": { ... },
  "message": "操作成功"
}
```

### 错误响应
```json
{
  "success": false,
  "error": "错误信息",
  "detail": "详细错误描述"
}
```

## API端点

### 1. 配置管理 API

#### 1.1 LLM提供商配置

##### 获取所有LLM提供商
```http
GET /api/config/llm
```

**响应示例:**
```json
{
  "providers": [
    {
      "name": "openai",
      "model": "gpt-4-turbo-preview",
      "api_type": "openai",
      "base_url": "https://api.openai.com/v1",
      "enabled": true
    },
    {
      "name": "anthropic",
      "model": "claude-3-opus-20240229",
      "api_type": "anthropic",
      "base_url": "https://api.anthropic.com",
      "enabled": true
    }
  ],
  "default_provider": "openai"
}
```

##### 添加/更新LLM提供商
```http
POST /api/config/llm
```

**请求体:**
```json
{
  "provider_name": "openai",
  "api_key": "sk-...",
  "base_url": "https://api.openai.com/v1",
  "model": "gpt-4-turbo-preview",
  "api_type": "openai",
  "enabled": true
}
```

**响应:**
```json
{
  "success": true,
  "message": "LLM提供商配置已保存"
}
```

##### 验证LLM提供商
```http
POST /api/config/llm/validate
```

**请求体:**
```json
{
  "provider_name": "openai"
}
```

**响应:**
```json
{
  "valid": true,
  "message": "API连接验证成功"
}
```

#### 1.2 搜索提供商配置

##### 获取搜索配置
```http
GET /api/config/search
```

**响应示例:**
```json
{
  "providers": {
    "serpapi": {
      "enabled": false
    },
    "tavily": {
      "enabled": false
    }
  },
  "default_provider": "mcp"
}
```

##### 更新搜索配置
```http
POST /api/config/search
```

**请求体:**
```json
{
  "provider": "serpapi",
  "api_key": "your-api-key",
  "enabled": true
}
```

#### 1.3 MCP服务器配置

##### 获取MCP配置
```http
GET /api/config/mcp
```

**响应示例:**
```json
{
  "mcpServers": {
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": ["--from", "iflow-mcp_searxng-simple-mcp", "searxng-simple-mcp"],
      "enabled": true
    }
  }
}
```

##### 更新MCP配置
```http
POST /api/config/mcp
```

**请求体:**
```json
{
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "your-api-key"
      }
    }
  }
}
```

##### 获取MCP工具列表
```http
GET /api/config/mcp/tools
```

**响应示例:**
```json
{
  "tools": [
    {
      "server": "searxng-simple-mcp",
      "name": "search",
      "description": "Search the web using SearXNG"
    }
  ]
}
```

### 2. 项目管理 API

#### 2.1 获取所有项目
```http
GET /api/projects
```

**响应示例:**
```json
{
  "projects": [
    {
      "id": "uuid-1",
      "name": "新型健康零食",
      "category": "零食",
      "target_market": "年轻白领",
      "description": "低糖高蛋白健康零食",
      "status": "planning",
      "created_at": "2025-11-20T10:00:00Z",
      "updated_at": "2025-11-20T10:00:00Z"
    }
  ]
}
```

#### 2.2 创建项目
```http
POST /api/projects
```

**请求体:**
```json
{
  "name": "新型健康零食",
  "category": "零食",
  "target_market": "年轻白领",
  "description": "低糖高蛋白健康零食",
  "status": "planning"
}
```

**响应:**
```json
{
  "id": "uuid-1",
  "name": "新型健康零食",
  "category": "零食",
  "target_market": "年轻白领",
  "description": "低糖高蛋白健康零食",
  "status": "planning",
  "created_at": "2025-11-20T10:00:00Z",
  "updated_at": "2025-11-20T10:00:00Z"
}
```

#### 2.3 获取项目详情
```http
GET /api/projects/{project_id}
```

#### 2.4 更新项目
```http
PUT /api/projects/{project_id}
```

**请求体:**
```json
{
  "name": "更新后的项目名称",
  "status": "in_progress"
}
```

#### 2.5 删除项目
```http
DELETE /api/projects/{project_id}
```

**响应:**
```json
{
  "success": true,
  "message": "项目已删除"
}
```

### 3. 分析服务 API

#### 3.1 市场趋势分析
```http
POST /api/analysis/market-trends
```

**请求体:**
```json
{
  "query": "2025年健康零食趋势",
  "llm_provider": "openai",
  "project_id": "uuid-1"
}
```

**响应:**
```json
{
  "id": "analysis-uuid",
  "type": "market_trends",
  "query": "2025年健康零食趋势",
  "llm_provider": "openai",
  "analysis": {
    "summary": "市场趋势总结...",
    "key_trends": [
      "趋势1: 植物基产品持续增长",
      "趋势2: 功能性零食受欢迎"
    ],
    "opportunities": [
      "机会1: 高蛋白零食市场空白",
      "机会2: 可持续包装需求"
    ],
    "risks": [
      "风险1: 原材料价格上涨",
      "风险2: 监管政策变化"
    ]
  },
  "search_results": [...],
  "created_at": "2025-11-20T10:00:00Z"
}
```

#### 3.2 竞品分析
```http
POST /api/analysis/competitor
```

**请求体:**
```json
{
  "competitor_name": "某品牌健康零食",
  "llm_provider": "anthropic",
  "project_id": "uuid-1"
}
```

**响应:**
```json
{
  "id": "analysis-uuid",
  "type": "competitor",
  "query": "某品牌健康零食",
  "analysis": {
    "summary": "竞品分析总结...",
    "features": ["特点1", "特点2"],
    "pricing": "价格策略分析",
    "target_audience": "目标人群分析",
    "positioning": "市场定位分析",
    "comparison": {
      "strengths": ["优势1", "优势2"],
      "weaknesses": ["劣势1", "劣势2"]
    },
    "strategy_recommendations": ["建议1", "建议2"]
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

#### 3.3 消费者洞察分析
```http
POST /api/analysis/consumer-insights
```

**请求体:**
```json
{
  "target_audience": "25-35岁健身人群",
  "llm_provider": "openai",
  "project_id": "uuid-1"
}
```

**响应:**
```json
{
  "id": "analysis-uuid",
  "type": "consumer_insights",
  "query": "25-35岁健身人群",
  "analysis": {
    "summary": "消费者洞察总结...",
    "demographics": {
      "age_range": "25-35岁",
      "income_level": "中高收入",
      "lifestyle": "注重健康和健身"
    },
    "pain_points": ["痛点1", "痛点2"],
    "preferences": ["偏好1", "偏好2"],
    "buying_motivations": ["动机1", "动机2"],
    "product_recommendations": ["建议1", "建议2"]
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

#### 3.4 成分研究
```http
POST /api/analysis/ingredient
```

**请求体:**
```json
{
  "ingredient_name": "乳清蛋白",
  "llm_provider": "openai",
  "project_id": "uuid-1"
}
```

**响应:**
```json
{
  "id": "analysis-uuid",
  "type": "ingredient",
  "query": "乳清蛋白",
  "analysis": {
    "summary": "成分分析总结...",
    "nutritional_value": "营养价值分析",
    "functional_properties": ["功能特性1", "功能特性2"],
    "applications": ["应用场景1", "应用场景2"],
    "pairing_suggestions": ["搭配建议1", "搭配建议2"],
    "allergens": ["过敏原信息"],
    "regulatory_notes": ["法规限制说明"],
    "formulation_recommendations": ["配方建议1", "配方建议2"]
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

### 4. 创新建议 API

#### 4.1 生成创新建议
```http
POST /api/innovation/generate
```

**请求体:**
```json
{
  "category": "饮料",
  "target_market": "健身人群",
  "constraints": ["低糖", "高蛋白"],
  "llm_provider": "anthropic",
  "project_id": "uuid-1"
}
```

**响应:**
```json
{
  "suggestions": [
    {
      "id": "innovation-uuid-1",
      "title": "植物基蛋白能量饮",
      "description": "详细描述...",
      "features": ["特点1", "特点2"],
      "target_audience": "目标人群描述",
      "selling_points": ["卖点1", "卖点2"],
      "challenges": ["挑战1", "挑战2"],
      "rating": null,
      "notes": null,
      "created_at": "2025-11-20T10:00:00Z"
    }
  ]
}
```

#### 4.2 评分创新建议
```http
POST /api/innovation/{innovation_id}/rate
```

**请求体:**
```json
{
  "rating": 5,
  "notes": "非常有潜力的创新方向"
}
```

**响应:**
```json
{
  "success": true,
  "message": "评分已保存"
}
```

### 5. 文档生成 API

#### 5.1 获取文档模板
```http
GET /api/documents/templates
```

**响应:**
```json
{
  "templates": [
    {
      "type": "product_brief",
      "name": "产品简报",
      "description": "简洁的产品概述文档"
    },
    {
      "type": "market_analysis",
      "name": "市场分析报告",
      "description": "详细的市场分析报告"
    },
    {
      "type": "product_spec",
      "name": "产品规格书",
      "description": "完整的产品规格说明"
    }
  ]
}
```

#### 5.2 生成文档
```http
POST /api/documents/generate
```

**请求体:**
```json
{
  "template_type": "product_brief",
  "title": "新型健康零食产品简报",
  "data": {
    "product_name": "蛋白能量棒",
    "category": "零食",
    "target_market": "健身人群"
  },
  "llm_provider": "openai",
  "project_id": "uuid-1"
}
```

**响应:**
```json
{
  "id": "document-uuid",
  "template_type": "product_brief",
  "title": "新型健康零食产品简报",
  "content": "# 产品简报\n\n## 产品概述\n...",
  "created_at": "2025-11-20T10:00:00Z",
  "updated_at": "2025-11-20T10:00:00Z"
}
```

#### 5.3 导出文档
```http
POST /api/documents/export
```

**请求体:**
```json
{
  "document_id": "document-uuid",
  "format": "pdf"
}
```

**响应:**
```json
{
  "success": true,
  "file_path": "/data/exports/document-uuid.pdf",
  "download_url": "/api/documents/download/document-uuid.pdf"
}
```

### 6. 历史记录 API

#### 6.1 获取历史记录
```http
GET /api/history?limit=50&offset=0&action_type=analysis
```

**查询参数:**
- `limit`: 返回记录数量（默认50）
- `offset`: 偏移量（默认0）
- `action_type`: 过滤类型（可选）

**响应:**
```json
{
  "history": [
    {
      "id": "history-uuid",
      "action_type": "market_trends_analysis",
      "query": "2025年健康零食趋势",
      "result_id": "analysis-uuid",
      "created_at": "2025-11-20T10:00:00Z"
    }
  ],
  "total": 100,
  "limit": 50,
  "offset": 0
}
```

### 7. 收藏管理 API

#### 7.1 添加收藏
```http
POST /api/favorites
```

**请求体:**
```json
{
  "item_type": "analysis",
  "item_id": "analysis-uuid",
  "title": "2025年健康零食趋势分析",
  "folder_id": "folder-uuid"
}
```

**响应:**
```json
{
  "id": "favorite-uuid",
  "item_type": "analysis",
  "item_id": "analysis-uuid",
  "title": "2025年健康零食趋势分析",
  "folder_id": "folder-uuid",
  "created_at": "2025-11-20T10:00:00Z"
}
```

#### 7.2 获取收藏列表
```http
GET /api/favorites?folder_id=folder-uuid
```

**响应:**
```json
{
  "favorites": [
    {
      "id": "favorite-uuid",
      "item_type": "analysis",
      "item_id": "analysis-uuid",
      "title": "2025年健康零食趋势分析",
      "folder_id": "folder-uuid",
      "created_at": "2025-11-20T10:00:00Z"
    }
  ]
}
```

#### 7.3 删除收藏
```http
DELETE /api/favorites/{favorite_id}
```

#### 7.4 创建收藏夹
```http
POST /api/favorites/folders
```

**请求体:**
```json
{
  "name": "市场分析收藏"
}
```

**响应:**
```json
{
  "id": "folder-uuid",
  "name": "市场分析收藏",
  "created_at": "2025-11-20T10:00:00Z"
}
```

### 8. 数据导入导出 API

#### 8.1 导出单个项目
```http
POST /api/export/project/{project_id}
```

**响应:**
```json
{
  "success": true,
  "file_path": "/data/exports/project_xxx_20251120.json",
  "download_url": "/api/export/download/project_xxx_20251120.json"
}
```

#### 8.2 导出所有项目
```http
POST /api/export/all
```

**响应:**
```json
{
  "success": true,
  "file_path": "/data/exports/all_projects_20251120.zip",
  "download_url": "/api/export/download/all_projects_20251120.zip"
}
```

#### 8.3 导入项目数据
```http
POST /api/import
Content-Type: multipart/form-data
```

**请求体:**
- `file`: 上传的JSON或ZIP文件

**响应:**
```json
{
  "success": true,
  "message": "成功导入3个项目",
  "imported_projects": ["project-uuid-1", "project-uuid-2", "project-uuid-3"]
}
```

## 错误代码

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 503 | 外部服务不可用（LLM API、搜索API等） |

## 常见错误示例

### LLM API调用失败
```json
{
  "success": false,
  "error": "LLM API调用失败",
  "detail": "API密钥无效或已过期"
}
```

### 搜索服务不可用
```json
{
  "success": false,
  "error": "搜索服务不可用",
  "detail": "未配置任何可用的搜索提供商"
}
```

### 项目不存在
```json
{
  "success": false,
  "error": "项目不存在",
  "detail": "找不到ID为xxx的项目"
}
```

## 速率限制

本地应用无速率限制。但请注意：
- LLM API调用受提供商速率限制约束
- 搜索API调用受提供商速率限制约束

## 交互式API文档

启动后端服务后，可访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

这些页面提供完整的API交互式文档，可直接测试API调用。
