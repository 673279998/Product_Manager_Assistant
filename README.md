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

> 💡 **新用户？** 查看[快速入门指南](docs/USER_GUIDE.md#快速入门)，5分钟快速上手！

### 使用启动脚本（推荐）

最简单的方式是使用提供的启动脚本：

**Linux/macOS:**
```bash
chmod +x start.sh stop.sh
./start.sh
```

**Windows:**
```bash
start.bat
```

脚本会自动：
- 检查系统要求
- 创建虚拟环境
- 安装所有依赖
- 初始化数据库
- 启动前后端服务

停止应用：
```bash
# Linux/macOS
./stop.sh

# Windows
stop.bat
```

### 手动安装

#### 系统要求

- Python 3.10 或更高版本
- Node.js 18 或更高版本
- (可选) uv/uvx - 用于运行Python MCP服务器
- (可选) npx - 用于运行Node.js MCP服务器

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

# 初始化数据库
python -c "from app.models.database import init_db; init_db()"

# 运行数据库迁移
python backend/migrations/run_migrations.py
```

#### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install
```

#### 4. 启动服务

**后端:**
```bash
cd backend
# 确保虚拟环境已激活
uvicorn app.main:app --reload --port 8000
```

**前端:**
```bash
cd frontend
npm run dev
```

### 访问应用

- 前端应用: http://localhost:5173
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 配置说明

### 快速配置

首次使用需要在设置页面配置LLM提供商：

1. 打开应用设置页面
2. 添加LLM提供商（OpenAI、Anthropic或兼容服务）
3. 输入API密钥、Base URL、模型名称
4. 验证连接并保存

### 详细配置指南

完整的配置选项和示例请参考：
- **[配置指南](docs/USER_GUIDE.md#配置指南)** - 详细的配置说明和最佳实践

### 支持的服务

**LLM提供商:**
- OpenAI官方 (GPT-4, GPT-3.5)
- Anthropic官方 (Claude 3)
- DeepSeek、智谱AI等兼容OpenAI格式的服务
- 本地Ollama

**搜索服务:**
- MCP搜索工具（推荐）: SearXNG、Brave Search、Exa等
- 传统搜索API: SerpAPI、Tavily

详细配置方法请查看[配置指南](docs/USER_GUIDE.md#配置指南)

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

## 文档

### 完整文档

- **[用户手册](docs/USER_GUIDE.md)** - 包含快速入门、配置、部署及常见问题
- **[LangChain重构指南](docs/LANGCHAIN_MIGRATION_GUIDE.md)** - 架构重构说明
- **[前端错误处理](docs/ERROR_HANDLING.md)** - 前端错误处理机制说明
- **[后端服务文档](backend/app/services/README.md)** - 后端服务层详细文档
- **[环境配置](.env.example)** - 环境变量配置示例

### 在线API文档

启动后端服务后，访问以下地址查看交互式API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 数据安全

- API密钥使用Fernet对称加密存储
- 所有数据本地存储，不上传云端
- 配置文件权限控制
- 详细安全配置请参考[部署指南](docs/USER_GUIDE.md#部署指南)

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
- 详细故障排查请参考[部署指南](docs/USER_GUIDE.md#部署指南)

### 3. 前端无法连接后端

确保：
- 后端服务已启动在8000端口
- 前端代理配置正确（vite.config.ts）

### 4. 启动脚本执行失败

**Linux/macOS:**
```bash
# 确保脚本有执行权限
chmod +x start.sh stop.sh
```

**Windows:**
```bash
# 以管理员身份运行
# 右键点击 start.bat -> 以管理员身份运行
```

更多问题请查看[部署指南](docs/USER_GUIDE.md#部署指南)

## 性能优化

应用已包含多项性能优化：
- 数据库索引优化
- React Query缓存
- 虚拟滚动
- 代码分割和懒加载

详细优化配置请参考[部署指南](docs/USER_GUIDE.md#部署指南)

## 备份和恢复

重要数据文件位置：
- 数据库: `data/database.db`
- 配置文件: `data/config.json`
- 导出文件: `data/exports/`

备份策略请参考[部署指南](docs/USER_GUIDE.md#部署指南)

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

贡献指南：
1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 联系方式

如有问题或建议，请通过Issue联系我们。

## 致谢

感谢以下开源项目：
- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Python Web框架
- [React](https://react.dev/) - 用户界面库
- [Vite](https://vitejs.dev/) - 下一代前端构建工具
- [TailwindCSS](https://tailwindcss.com/) - 实用优先的CSS框架
- [MCP](https://modelcontextprotocol.io/) - Model Context Protocol
