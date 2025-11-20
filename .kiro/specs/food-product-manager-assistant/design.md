# 设计文档

## 概述

食品产品经理助手是一个本地运行的全栈Web应用，采用前后端分离架构。系统通过集成OpenAI和Anthropic的大模型API以及网络搜索API，为食品产品经理提供智能化的产品开发支持工具。

### 技术栈选择

**前端:**
- React 18 + TypeScript - 现代化的UI开发框架
- Vite - 快速的开发构建工具
- TailwindCSS - 实用优先的CSS框架
- React Router - 客户端路由
- Zustand - 轻量级状态管理
- React Query - 服务端状态管理和缓存
- Axios - HTTP客户端

**后端:**
- Python 3.10+ - 主要编程语言
- FastAPI - 高性能异步Web框架
- SQLite - 轻量级本地数据库
- SQLAlchemy - ORM框架
- Pydantic - 数据验证
- cryptography - API密钥加密
- mcp - Model Context Protocol Python SDK (客户端库，用于连接MCP服务器)

**MCP依赖说明:**
- 应用需要安装 `mcp` Python包作为客户端
- MCP服务器（如searxng-simple-mcp）通过配置的命令（uvx/npx）动态启动，无需预安装
- 用户需要确保系统已安装 `uvx`（Python包管理器）或 `npx`（Node.js包管理器）

**LLM集成:**
- OpenAI Python SDK - OpenAI API客户端
- Anthropic Python SDK - Anthropic API客户端

**搜索集成:**
- SerpAPI 或 Tavily API - 网络搜索服务
- MCP (Model Context Protocol) - 支持MCP搜索工具集成

**文档导出:**
- python-docx - Word文档生成
- reportlab - PDF生成
- markdown - Markdown处理

## 架构设计

### 系统架构图

```mermaid
graph TB
    subgraph "前端层 - React"
        UI[用户界面]
        Store[状态管理 Zustand]
        Router[路由管理]
    end
    
    subgraph "后端层 - FastAPI"
        API[REST API]
        Service[业务逻辑层]
        LLM[LLM服务层]
        Search[搜索服务层]
    end
    
    subgraph "数据层"
        DB[(SQLite数据库)]
        Config[配置文件]
        Files[本地文件系统]
    end
    
    subgraph "外部服务"
        OpenAI[OpenAI API]
        Anthropic[Anthropic API]
        SearchAPI[搜索API]
    end
    
    UI --> API
    API --> Service
    Service --> LLM
    Service --> Search
    Service --> DB
    Service --> Config
    Service --> Files
    LLM --> OpenAI
    LLM --> Anthropic
    Search --> SearchAPI
```

### 目录结构

```
food-product-manager-assistant/
├── frontend/                 # 前端应用
│   ├── src/
│   │   ├── components/      # React组件
│   │   ├── pages/           # 页面组件
│   │   ├── stores/          # Zustand状态管理
│   │   ├── services/        # API调用服务
│   │   ├── types/           # TypeScript类型定义
│   │   ├── utils/           # 工具函数
│   │   └── App.tsx          # 应用入口
│   ├── package.json
│   └── vite.config.ts
│
├── backend/                  # 后端应用
│   ├── app/
│   │   ├── api/             # API路由
│   │   ├── services/        # 业务逻辑
│   │   ├── models/          # 数据模型
│   │   ├── schemas/         # Pydantic模式
│   │   ├── core/            # 核心配置
│   │   └── main.py          # 应用入口
│   ├── requirements.txt
│   └── alembic/             # 数据库迁移
│
├── data/                     # 数据目录
│   ├── database.db          # SQLite数据库
│   ├── config.json          # 加密配置
│   └── exports/             # 导出文件
│
└── README.md
```

## 组件和接口设计

### 前端组件架构

#### 页面组件

1. **DashboardPage** - 仪表盘主页
   - 显示最近项目
   - 快速操作入口
   - 统计信息

2. **ProjectsPage** - 项目管理页面
   - 项目列表
   - 创建/编辑/删除项目
   - 项目详情视图

3. **AnalysisPage** - 分析工具页面
   - 市场趋势分析
   - 竞品分析
   - 消费者洞察
   - 配方研究

4. **InnovationPage** - 创新建议页面
   - 产品创新生成器
   - 创意评分和管理

5. **DocumentsPage** - 文档生成页面
   - 模板选择
   - 文档编辑器
   - 导出功能

6. **HistoryPage** - 历史记录页面
   - 搜索历史
   - 收藏管理

7. **SettingsPage** - 设置页面
   - LLM提供商配置
     - 添加/编辑提供商（名称、API密钥、Base URL、模型、API类型）
     - 支持OpenAI官方、Anthropic官方及兼容服务
     - 提供商列表和启用/禁用
   - 搜索提供商配置（SerpAPI、Tavily、MCP）
   - MCP服务器管理
   - 导入/导出数据

#### 核心组件

1. **ProjectCard** - 项目卡片组件
2. **AnalysisForm** - 分析请求表单
3. **ResultDisplay** - 结果展示组件
4. **LLMSelector** - LLM提供商选择器
5. **MarkdownEditor** - Markdown编辑器
6. **ExportDialog** - 导出对话框

### 后端API接口设计

#### 1. 配置管理 API

```
POST   /api/config/llm
GET    /api/config/llm
PUT    /api/config/llm
POST   /api/config/llm/validate

POST   /api/config/search
GET    /api/config/search
PUT    /api/config/search

POST   /api/config/mcp
GET    /api/config/mcp
PUT    /api/config/mcp
GET    /api/config/mcp/tools
```

**请求/响应示例:**
```json
// POST /api/config/llm
{
  "provider_name": "openai",
  "api_key": "sk-...",
  "base_url": "https://api.openai.com/v1",
  "model": "gpt-4",
  "api_type": "openai"
}

// 或配置兼容OpenAI格式的第三方服务
{
  "provider_name": "deepseek",
  "api_key": "sk-...",
  "base_url": "https://api.deepseek.com/v1",
  "model": "deepseek-chat",
  "api_type": "openai"
}

// 响应
{
  "success": true,
  "message": "API密钥已保存并验证成功"
}

// POST /api/config/mcp
{
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "your-api-key"
      }
    },
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": [
        "--from",
        "iflow-mcp_searxng-simple-mcp",
        "searxng-simple-mcp"
      ],
      "values": {}
    }
  }
}

// GET /api/config/mcp/tools - 列出所有可用的MCP工具
{
  "tools": [
    {
      "server": "brave-search",
      "name": "brave_web_search",
      "description": "Search the web using Brave Search API"
    }
  ]
}
```

#### 2. 项目管理 API

```
GET    /api/projects
POST   /api/projects
GET    /api/projects/{id}
PUT    /api/projects/{id}
DELETE /api/projects/{id}
```

**数据模型:**
```json
{
  "id": "uuid",
  "name": "新型健康零食",
  "category": "零食",
  "target_market": "年轻白领",
  "description": "...",
  "status": "planning",
  "created_at": "2025-11-20T10:00:00Z",
  "updated_at": "2025-11-20T10:00:00Z"
}
```

#### 3. 分析服务 API

```
POST   /api/analysis/market-trends
POST   /api/analysis/competitor
POST   /api/analysis/consumer-insights
POST   /api/analysis/ingredient
```

**请求示例:**
```json
// POST /api/analysis/market-trends
{
  "query": "2025年健康零食趋势",
  "llm_provider": "openai",
  "project_id": "uuid"
}

// 响应
{
  "id": "analysis-uuid",
  "type": "market_trends",
  "query": "2025年健康零食趋势",
  "search_results": [...],
  "analysis": {
    "summary": "...",
    "key_trends": [...],
    "opportunities": [...],
    "risks": [...]
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

#### 4. 创新建议 API

```
POST   /api/innovation/generate
POST   /api/innovation/{id}/rate
```

**请求示例:**
```json
// POST /api/innovation/generate
{
  "category": "饮料",
  "target_market": "健身人群",
  "constraints": ["低糖", "高蛋白"],
  "llm_provider": "anthropic"
}

// 响应
{
  "suggestions": [
    {
      "id": "uuid",
      "title": "植物基蛋白能量饮",
      "description": "...",
      "features": [...],
      "target_audience": "...",
      "selling_points": [...],
      "challenges": [...]
    }
  ]
}
```

#### 5. 文档生成 API

```
GET    /api/documents/templates
POST   /api/documents/generate
POST   /api/documents/export
```

#### 6. 历史和收藏 API

```
GET    /api/history
POST   /api/favorites
GET    /api/favorites
DELETE /api/favorites/{id}
POST   /api/favorites/folders
```

#### 7. 数据导入导出 API

```
POST   /api/export/project/{id}
POST   /api/export/all
POST   /api/import
```

## 数据模型设计

### 数据库表结构

#### 1. projects 表
```sql
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    target_market TEXT,
    description TEXT,
    status TEXT DEFAULT 'planning',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 2. analyses 表
```sql
CREATE TABLE analyses (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    type TEXT NOT NULL,
    query TEXT NOT NULL,
    llm_provider TEXT NOT NULL,
    search_results TEXT,
    analysis_result TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);
```

#### 3. innovations 表
```sql
CREATE TABLE innovations (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    features TEXT,
    rating INTEGER,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);
```

#### 4. documents 表
```sql
CREATE TABLE documents (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    template_type TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);
```

#### 5. history 表
```sql
CREATE TABLE history (
    id TEXT PRIMARY KEY,
    action_type TEXT NOT NULL,
    query TEXT,
    result_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 6. favorites 表
```sql
CREATE TABLE favorites (
    id TEXT PRIMARY KEY,
    folder_id TEXT,
    item_type TEXT NOT NULL,
    item_id TEXT NOT NULL,
    title TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (folder_id) REFERENCES favorite_folders(id) ON DELETE SET NULL
);
```

#### 7. favorite_folders 表
```sql
CREATE TABLE favorite_folders (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 配置文件结构

**config.json** (加密存储)
```json
{
  "llm_providers": {
    "openai": {
      "api_key": "encrypted_key",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4-turbo-preview",
      "enabled": true
    },
    "anthropic": {
      "api_key": "encrypted_key",
      "base_url": "https://api.anthropic.com",
      "model": "claude-3-opus-20240229",
      "enabled": true
    },
    "custom_openai_compatible": {
      "api_key": "encrypted_key",
      "base_url": "https://your-provider.com/v1",
      "model": "custom-model-name",
      "api_type": "openai",
      "enabled": false
    },
    "custom_anthropic_compatible": {
      "api_key": "encrypted_key",
      "base_url": "https://your-provider.com",
      "model": "custom-model-name",
      "api_type": "anthropic",
      "enabled": false
    }
  },
  "default_provider": "openai",
  "search_providers": {
    "serpapi": {
      "api_key": "encrypted_key",
      "enabled": false
    },
    "tavily": {
      "api_key": "encrypted_key",
      "enabled": false
    }
  },
  "default_search_provider": "mcp",
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "encrypted_key"
      }
    },
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": [
        "--from",
        "iflow-mcp_searxng-simple-mcp",
        "searxng-simple-mcp"
      ],
      "values": {}
    },
    "exa-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-exa"],
      "env": {
        "EXA_API_KEY": "encrypted_key"
      }
    }
  }
}
```

## MCP集成说明

### MCP使用方式详解

在本项目中，MCP（Model Context Protocol）的使用涉及两个不同的角色，务必区分清楚：

#### 方式一：我们的应用作为MCP客户端

**角色:** 我们的Python后端应用是MCP客户端

**实现方式:**
```python
# 需要安装: pip install mcp
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# 我们的代码启动并连接到MCP服务器
server_params = StdioServerParameters(
    command="uvx",
    args=["--from", "iflow-mcp_searxng-simple-mcp", "searxng-simple-mcp"]
)
stdio_transport = await stdio_client(server_params)
session = ClientSession(stdio_transport[0], stdio_transport[1])
await session.initialize()

# 调用MCP服务器提供的工具
result = await session.call_tool("search", {"query": "健康零食趋势"})
```

**关键点:**
- 我们的应用需要安装 `mcp` Python包
- 我们的代码负责启动MCP服务器进程（通过subprocess）
- 我们通过stdio与MCP服务器通信
- MCP服务器（如searxng-simple-mcp）不需要预安装，uvx会自动下载运行

**用途:** 调用各种MCP搜索工具获取数据

---

#### 方式二：我们的应用作为MCP服务器（不在本项目范围内）

**角色:** 我们的应用提供MCP服务器，供其他应用（如Kiro IDE）调用

**实现方式:**
```python
# 需要安装: pip install mcp
from mcp.server import Server
from mcp.server.stdio import stdio_server

# 创建MCP服务器
app = Server("food-product-assistant")

@app.tool()
async def analyze_product(name: str) -> str:
    """分析产品"""
    return f"分析结果: {name}"

# 启动服务器
async def main():
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream)
```

**关键点:**
- 我们的应用需要安装 `mcp` Python包
- 我们的应用作为独立进程运行
- 其他应用（如IDE）通过stdio调用我们的工具
- 需要在其他应用的MCP配置中添加我们的服务器

**用途:** 让其他工具能够调用我们的产品分析功能（本项目不实现此功能）

---

### 本项目使用的方式

**本项目仅使用方式一：我们的应用作为MCP客户端**

我们的应用架构：
```
我们的FastAPI应用 (MCP客户端)
    ↓ 启动并连接
MCP服务器进程 (searxng-simple-mcp, brave-search等)
    ↓ 调用工具
外部搜索服务 (SearXNG, Brave API等)
```

**配置示例:**
```json
{
  "mcpServers": {
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": ["--from", "iflow-mcp_searxng-simple-mcp", "searxng-simple-mcp"]
    }
  }
}
```

这个配置告诉我们的应用：
1. 使用 `uvx` 命令启动MCP服务器
2. uvx会自动下载并运行 `iflow-mcp_searxng-simple-mcp` 包
3. 我们的应用通过stdio与这个服务器通信
4. 调用服务器提供的搜索工具

**不要混淆:**
- ❌ 我们不是在Kiro IDE中配置MCP来调用我们的应用
- ✅ 我们是在我们的应用中配置MCP来调用外部搜索工具

## 核心服务设计

### 1. LLM服务层

**LLMService类:**
```python
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

class LLMService:
    def __init__(self, config: dict):
        """
        初始化LLM服务
        
        config格式:
        {
            "provider_name": {
                "api_key": "...",
                "base_url": "https://...",
                "model": "...",
                "api_type": "openai" | "anthropic"
            }
        }
        """
        self.providers = {}
        for name, provider_config in config.items():
            if provider_config.get("enabled", True):
                self.providers[name] = self._init_provider(name, provider_config)
    
    def _init_provider(self, name: str, config: dict):
        """初始化LLM提供商客户端"""
        api_type = config.get("api_type", "openai")
        
        if api_type == "openai":
            # 支持OpenAI官方和兼容OpenAI API的服务
            return {
                "client": AsyncOpenAI(
                    api_key=config["api_key"],
                    base_url=config.get("base_url", "https://api.openai.com/v1")
                ),
                "model": config["model"],
                "type": "openai"
            }
        elif api_type == "anthropic":
            # 支持Anthropic官方和兼容Anthropic API的服务
            return {
                "client": AsyncAnthropic(
                    api_key=config["api_key"],
                    base_url=config.get("base_url", "https://api.anthropic.com")
                ),
                "model": config["model"],
                "type": "anthropic"
            }
        else:
            raise ValueError(f"不支持的API类型: {api_type}")
    
    async def generate(
        self, 
        prompt: str, 
        provider_name: str = "openai",
        system_prompt: str = None,
        temperature: float = 0.7
    ) -> str:
        """
        统一的LLM调用接口
        
        根据provider的api_type自动选择正确的调用方式
        """
        if provider_name not in self.providers:
            raise ValueError(f"未配置的提供商: {provider_name}")
        
        provider = self.providers[provider_name]
        
        if provider["type"] == "openai":
            return await self._generate_openai(
                provider["client"], 
                provider["model"],
                prompt, 
                system_prompt,
                temperature
            )
        elif provider["type"] == "anthropic":
            return await self._generate_anthropic(
                provider["client"],
                provider["model"],
                prompt,
                system_prompt,
                temperature
            )
    
    async def _generate_openai(
        self,
        client: AsyncOpenAI,
        model: str,
        prompt: str,
        system_prompt: str,
        temperature: float
    ) -> str:
        """OpenAI格式的API调用"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    async def _generate_anthropic(
        self,
        client: AsyncAnthropic,
        model: str,
        prompt: str,
        system_prompt: str,
        temperature: float
    ) -> str:
        """Anthropic格式的API调用"""
        response = await client.messages.create(
            model=model,
            max_tokens=4096,
            system=system_prompt if system_prompt else "",
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature
        )
        return response.content[0].text
    
    async def stream_generate(
        self, 
        prompt: str, 
        provider_name: str = "openai",
        system_prompt: str = None
    ) -> AsyncIterator[str]:
        """流式生成接口"""
        if provider_name not in self.providers:
            raise ValueError(f"未配置的提供商: {provider_name}")
        
        provider = self.providers[provider_name]
        
        if provider["type"] == "openai":
            async for chunk in self._stream_openai(
                provider["client"],
                provider["model"],
                prompt,
                system_prompt
            ):
                yield chunk
        elif provider["type"] == "anthropic":
            async for chunk in self._stream_anthropic(
                provider["client"],
                provider["model"],
                prompt,
                system_prompt
            ):
                yield chunk
    
    def list_providers(self) -> List[dict]:
        """列出所有已配置的提供商"""
        return [
            {
                "name": name,
                "model": provider["model"],
                "type": provider["type"]
            }
            for name, provider in self.providers.items()
        ]
```

### 2. 搜索服务层

**SearchService类:**
```python
class SearchService:
    def __init__(self, config: SearchConfig):
        self.serpapi_client = SerpAPI(api_key=config.serpapi_key) if config.serpapi_key else None
        self.tavily_client = Tavily(api_key=config.tavily_key) if config.tavily_key else None
        self.mcp_client = MCPClient(config.mcp_servers) if config.mcp_servers else None
    
    async def search(
        self, 
        query: str, 
        provider: str = "auto",
        num_results: int = 10
    ) -> List[SearchResult]:
        """执行网络搜索，支持多种搜索提供商"""
        if provider == "mcp" and self.mcp_client:
            return await self._search_via_mcp(query, num_results)
        elif provider == "tavily" and self.tavily_client:
            return await self._search_via_tavily(query, num_results)
        elif provider == "serpapi" and self.serpapi_client:
            return await self._search_via_serpapi(query, num_results)
        else:
            # 自动选择可用的搜索提供商
            return await self._auto_search(query, num_results)
    
    async def _search_via_mcp(
        self, 
        query: str, 
        num_results: int
    ) -> List[SearchResult]:
        """通过MCP工具执行搜索"""
        # 调用配置的MCP搜索工具
        pass
    
    def format_results_for_llm(
        self, 
        results: List[SearchResult]
    ) -> str:
        """格式化搜索结果供LLM使用"""
        pass
    
    def list_available_providers(self) -> List[str]:
        """列出可用的搜索提供商"""
        providers = []
        if self.serpapi_client:
            providers.append("serpapi")
        if self.tavily_client:
            providers.append("tavily")
        if self.mcp_client:
            providers.extend(self.mcp_client.list_search_tools())
        return providers
```

**MCP客户端集成:**
```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class MCPClient:
    def __init__(self, mcp_servers_config: dict):
        """
        初始化MCP客户端
        
        依赖: pip install mcp
        
        mcp_servers_config格式:
        {
            "server-name": {
                "command": "uvx",
                "args": ["--from", "package", "command"],
                "env": {"KEY": "value"},
                "values": {}
            }
        }
        
        MCP服务器通过stdio传输启动，无需预安装
        """
        self.servers = {}
        for server_name, server_config in mcp_servers_config.items():
            self.servers[server_name] = self._connect_server(
                server_name, 
                server_config
            )
    
    async def _connect_server(
        self, 
        name: str, 
        config: dict
    ) -> ClientSession:
        """
        连接到MCP服务器
        
        使用stdio传输启动MCP服务器进程
        例如: uvx --from iflow-mcp_searxng-simple-mcp searxng-simple-mcp
        """
        server_params = StdioServerParameters(
            command=config["command"],
            args=config["args"],
            env=config.get("env", {})
        )
        
        # 启动服务器并建立连接
        stdio_transport = await stdio_client(server_params)
        session = ClientSession(stdio_transport[0], stdio_transport[1])
        await session.initialize()
        
        return session
    
    async def call_tool(
        self, 
        server_name: str, 
        tool_name: str, 
        arguments: dict
    ) -> Any:
        """调用MCP工具"""
        if server_name not in self.servers:
            raise ValueError(f"MCP服务器 {server_name} 未配置")
        
        server = self.servers[server_name]
        return await server.call_tool(tool_name, arguments)
    
    def list_all_tools(self) -> dict:
        """列出所有MCP服务器的工具"""
        all_tools = {}
        for server_name, server in self.servers.items():
            tools = server.list_tools()
            all_tools[server_name] = [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "inputSchema": tool.inputSchema
                }
                for tool in tools
            ]
        return all_tools
    
    def list_search_tools(self) -> List[dict]:
        """列出所有可用的MCP搜索工具"""
        search_tools = []
        for server_name, server in self.servers.items():
            tools = server.list_tools()
            # 识别搜索相关的工具
            for tool in tools:
                if "search" in tool.name.lower() or "query" in tool.name.lower():
                    search_tools.append({
                        "server": server_name,
                        "name": tool.name,
                        "description": tool.description,
                        "full_name": f"mcp:{server_name}:{tool.name}"
                    })
        return search_tools
```

### 3. 分析服务层

**AnalysisService类:**
```python
class AnalysisService:
    def __init__(
        self, 
        llm_service: LLMService, 
        search_service: SearchService
    ):
        self.llm = llm_service
        self.search = search_service
    
    async def analyze_market_trends(
        self, 
        query: str, 
        provider: str
    ) -> MarketAnalysis:
        """市场趋势分析"""
        # 1. 搜索相关信息
        search_results = await self.search.search(query)
        
        # 2. 构建提示词
        prompt = self._build_market_analysis_prompt(
            query, 
            search_results
        )
        
        # 3. 调用LLM分析
        analysis = await self.llm.generate(prompt, provider)
        
        # 4. 解析和结构化结果
        return self._parse_market_analysis(analysis)
    
    async def analyze_competitor(
        self, 
        competitor_name: str, 
        provider: str
    ) -> CompetitorAnalysis:
        """竞品分析"""
        pass
    
    async def analyze_consumer_insights(
        self, 
        target_audience: str, 
        provider: str
    ) -> ConsumerInsights:
        """消费者洞察"""
        pass
```

### 4. 文档生成服务

**DocumentService类:**
```python
class DocumentService:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service
    
    async def generate_from_template(
        self, 
        template_type: str, 
        data: dict, 
        provider: str
    ) -> Document:
        """基于模板生成文档"""
        pass
    
    def export_to_markdown(self, document: Document) -> str:
        """导出为Markdown"""
        pass
    
    def export_to_pdf(self, document: Document, path: str):
        """导出为PDF"""
        pass
    
    def export_to_docx(self, document: Document, path: str):
        """导出为Word"""
        pass
```

## 错误处理

### 错误类型定义

```python
class AppException(Exception):
    """应用基础异常"""
    pass

class LLMAPIException(AppException):
    """LLM API调用异常"""
    pass

class SearchAPIException(AppException):
    """搜索API调用异常"""
    pass

class ConfigurationException(AppException):
    """配置异常"""
    pass

class DatabaseException(AppException):
    """数据库异常"""
    pass
```

### 错误处理策略

1. **API调用失败:**
   - 实现重试机制（最多3次）
   - 提供降级方案（切换到备用LLM提供商）
   - 记录详细错误日志

2. **网络超时:**
   - 设置合理的超时时间（90秒）
   - 提供取消操作选项
   - 显示进度指示器

3. **配置错误:**
   - 启动时验证配置
   - 提供友好的错误提示
   - 引导用户修复配置

4. **数据验证失败:**
   - 前端表单验证
   - 后端Pydantic验证
   - 返回具体的验证错误信息

## 测试策略

### 单元测试

**后端测试:**
- 使用pytest进行单元测试
- Mock外部API调用
- 测试覆盖率目标: 80%

**前端测试:**
- 使用Vitest + React Testing Library
- 组件单元测试
- 工具函数测试

### 集成测试

- API端到端测试
- 数据库操作测试
- LLM服务集成测试（使用测试API密钥）

### 手动测试

- 用户界面交互测试
- 跨浏览器兼容性测试
- 性能测试（大数据量场景）

## 安全考虑

### API密钥安全

1. **加密存储:**
   - 使用Fernet对称加密
   - 密钥派生自机器特征
   - 不在代码中硬编码密钥

2. **传输安全:**
   - 前后端通信使用HTTPS（生产环境）
   - API密钥不在日志中输出

### 数据安全

1. **本地存储:**
   - 数据库文件权限控制
   - 定期备份提醒

2. **输入验证:**
   - 防止SQL注入
   - XSS防护
   - 文件上传验证

## 性能优化

### 前端优化

1. **代码分割:**
   - 路由级别的懒加载
   - 组件按需加载

2. **缓存策略:**
   - React Query缓存API响应
   - 本地存储缓存配置

3. **UI优化:**
   - 虚拟滚动（大列表）
   - 防抖和节流

### 后端优化

1. **异步处理:**
   - FastAPI异步路由
   - 并发API调用

2. **数据库优化:**
   - 适当的索引
   - 查询优化

3. **缓存:**
   - 搜索结果缓存（短期）
   - LLM响应缓存（相同查询）

## 部署方案

### 系统依赖

**必需:**
- Python 3.11+
- Node.js 18+ (用于前端构建)

**可选（用于MCP服务器）:**
- `uv` 和 `uvx` - Python包管理器，用于运行Python MCP服务器
  - 安装: `pip install uv` 或参考 https://docs.astral.sh/uv/
- `npx` - Node.js包运行器，用于运行Node.js MCP服务器
  - 随Node.js自动安装

**Python依赖 (requirements.txt):**
```txt
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy>=2.0.0
pydantic>=2.0.0
cryptography>=41.0.0
openai>=1.3.0
anthropic>=0.7.0
mcp>=0.1.0
python-multipart
aiofiles
python-docx
reportlab
markdown
```

### 本地运行

**开发模式:**
```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

**生产模式:**
```bash
# 构建前端
cd frontend
npm run build

# 后端服务前端静态文件
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 打包分发

可选方案：
1. **PyInstaller** - 打包为独立可执行文件
2. **Electron** - 打包为桌面应用
3. **Docker** - 容器化部署

## 扩展性考虑

### 未来功能扩展

1. **多语言支持:**
   - i18n国际化框架
   - 多语言文档生成

2. **更多LLM提供商:**
   - 统一的LLM接口
   - 插件化架构

3. **高级分析功能:**
   - 数据可视化
   - 趋势预测

4. **协作功能:**
   - 可选的云同步
   - 团队共享（未来版本）
