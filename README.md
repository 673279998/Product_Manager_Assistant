# 食品产品经理助手

AI驱动的食品产品开发助手，帮助产品经理更高效地完成市场分析、竞品研究、产品创新等工作。

## 功能特性

- 🤖 **多LLM支持**: 集成OpenAI和Anthropic API，支持自定义兼容服务
- 🔍 **智能搜索**: 支持传统搜索API和MCP搜索工具
- 📊 **市场分析**: AI驱动的市场趋势分析和竞品研究
- 💡 **创新建议**: 基于市场数据生成产品创新方向
- 📝 **文档生成**: 自动生成产品简报、市场报告等文档
- 🔒 **本地运行**: 所有数据本地存储，API密钥加密保护

## 技术栈

### 后端
- Python 3.10+
- FastAPI - 高性能异步Web框架
- SQLite + SQLAlchemy - 数据存储
- OpenAI/Anthropic SDK - LLM集成
- MCP - Model Context Protocol客户端

### 前端
- React 18 + TypeScript
- Vite - 构建工具
- TailwindCSS - UI样式
- React Router - 路由管理
- Zustand - 状态管理
- React Query - 数据获取和缓存

## 快速开始

### 系统要求

- Python 3.10 或更高版本
- Node.js 18 或更高版本
- (可选) uv/uvx - 用于运行Python MCP服务器
- (可选) npx - 用于运行Node.js MCP服务器

### 安装步骤

#### 1. 克隆项目

```bash
git clone <repository-url>
cd food-product-manager-assistant
```

#### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

#### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install
```

### 运行应用

#### 启动后端服务

```bash
cd backend
# 确保虚拟环境已激活
uvicorn app.main:app --reload --port 8000
```

后端API将运行在 http://localhost:8000

#### 启动前端开发服务器

```bash
cd frontend
npm run dev
```

前端应用将运行在 http://localhost:5173

## 配置说明

### LLM提供商配置

首次使用需要在设置页面配置LLM提供商：

1. 打开应用设置页面
2. 添加LLM提供商（OpenAI、Anthropic或兼容服务）
3. 输入API密钥、Base URL、模型名称
4. 验证连接并保存

支持的配置示例：

**OpenAI官方:**
- API类型: openai
- Base URL: https://api.openai.com/v1
- 模型: gpt-4-turbo-preview

**Anthropic官方:**
- API类型: anthropic
- Base URL: https://api.anthropic.com
- 模型: claude-3-opus-20240229

**兼容OpenAI格式的第三方服务:**
- API类型: openai
- Base URL: https://your-provider.com/v1
- 模型: custom-model-name

### 搜索服务配置

支持以下搜索方式：

1. **传统搜索API**: SerpAPI、Tavily
2. **MCP搜索工具**: Brave Search、SearXNG等

MCP服务器配置示例：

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

## 项目结构

```
food-product-manager-assistant/
├── backend/              # 后端应用
│   ├── app/
│   │   ├── api/         # API路由
│   │   ├── services/    # 业务逻辑
│   │   ├── models/      # 数据模型
│   │   ├── schemas/     # Pydantic模式
│   │   ├── core/        # 核心配置
│   │   └── main.py      # 应用入口
│   └── requirements.txt
├── frontend/            # 前端应用
│   ├── src/
│   │   ├── components/  # React组件
│   │   ├── pages/       # 页面组件
│   │   ├── stores/      # 状态管理
│   │   ├── services/    # API服务
│   │   ├── types/       # TypeScript类型
│   │   └── utils/       # 工具函数
│   └── package.json
├── data/                # 数据目录
│   ├── database.db      # SQLite数据库
│   └── config.json      # 加密配置文件
└── README.md
```

## 开发指南

### 后端开发

后端使用FastAPI框架，遵循以下结构：

- `api/` - API路由定义
- `services/` - 业务逻辑层（LLM服务、搜索服务等）
- `models/` - SQLAlchemy数据模型
- `schemas/` - Pydantic请求/响应模式
- `core/` - 核心配置和工具

### 前端开发

前端使用React + TypeScript，遵循以下规范：

- 使用函数组件和Hooks
- 使用Zustand管理全局状态
- 使用React Query管理服务端状态
- 使用TailwindCSS编写样式

## API文档

启动后端服务后，访问以下地址查看API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 数据安全

- API密钥使用Fernet对称加密存储
- 所有数据本地存储，不上传云端
- 配置文件权限控制

## 常见问题

### 1. MCP服务器无法启动

确保已安装 `uv` 或 `npx`：

```bash
# 安装uv (Python包管理器)
pip install uv

# npx随Node.js自动安装
```

### 2. API连接失败

检查：
- API密钥是否正确
- Base URL是否正确
- 网络连接是否正常

### 3. 前端无法连接后端

确保：
- 后端服务已启动在8000端口
- 前端代理配置正确（vite.config.ts）

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题或建议，请通过Issue联系我们。
