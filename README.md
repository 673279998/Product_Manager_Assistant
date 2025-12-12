# 食品产品经理助手

AI驱动的食品产品开发助手，基于LangChain框架重构，帮助产品经理更高效地完成市场分析、竞品研究、产品创新等工作。

## 🚀 核心特性

### 🤖 AI智能分析
- **多LLM支持**: 集成OpenAI、Anthropic及兼容OpenAI格式的API服务
- **LangChain框架**: 基于LangChain重构，支持结构化输出和智能代理
- **MCP工具集成**: 支持Model Context Protocol，可扩展搜索和分析工具

### 📊 专业分析功能
- **市场趋势分析**: 分析市场动态、趋势和机会
- **竞品分析**: 分析竞争对手产品、策略和优劣势
- **消费者洞察**: 分析目标人群特征、需求和偏好
- **原料研究**: 分析食品原料特性、应用和法规要求

### 💡 创新与文档
- **产品创新建议**: 基于AI生成创新产品概念
- **智能文档生成**: 自动生成产品简报、市场报告等专业文档
- **项目化管理**: 完整的项目创建、管理和归档系统

### 🔒 数据安全与本地化
- **本地数据存储**: 所有数据存储在本地SQLite数据库
- **API密钥加密**: 使用Fernet对称加密保护敏感信息
- **离线可用**: 配置完成后可离线使用AI分析功能

## 🏗️ 技术架构

### 后端技术栈
- **Python 3.10+** - 核心编程语言
- **FastAPI** - 高性能异步Web框架
- **LangChain** - AI应用开发框架
- **SQLAlchemy** - ORM数据库操作
- **Pydantic** - 数据验证和序列化
- **SQLite** - 轻量级本地数据库

### 前端技术栈
- **React 18 + TypeScript** - 前端框架和类型安全
- **Vite** - 现代化构建工具
- **TailwindCSS** - 实用优先的CSS框架
- **React Router** - 客户端路由管理
- **Zustand** - 轻量级状态管理
- **React Query** - 服务端状态管理和缓存

## 🚀 快速开始

### 使用启动脚本（推荐）

最简单的方式是使用提供的启动脚本：

**Windows:**
```bash
start.bat
```

**Linux/macOS:**
```bash
chmod +x start.sh
./start.sh
```

启动脚本会自动完成：
- ✅ 检查Python和Node.js版本
- ✅ 创建Python虚拟环境
- ✅ 安装后端依赖
- ✅ 安装前端依赖
- ✅ 初始化数据库
- ✅ 启动前后端服务

停止应用：
```bash
# Windows
stop.bat

# Linux/macOS
./stop.sh
```

### 手动安装

#### 1. 克隆项目
```bash
git clone <repository-url>
cd Product_Manager_Assistant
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
```

#### 3. 前端设置
```bash
cd frontend

# 安装依赖
npm install
```

#### 4. 启动服务

**后端服务:**
```bash
cd backend
# 确保虚拟环境已激活
uvicorn app.main:app --reload --port 8000
```

**前端服务:**
```bash
cd frontend
npm run dev
```

### 访问应用
- **前端应用**: http://localhost:5173
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs (Swagger UI)

## ⚙️ 配置指南

### 首次配置步骤

1. **启动应用**后访问 http://localhost:5173
2. 进入**设置页面** → **LLM提供商**标签页
3. **添加LLM提供商**:
   - **提供商名称**: 自定义名称（如"OpenAI"）
   - **API密钥**: 您的LLM服务API密钥
   - **Base URL**: API服务地址（OpenAI官方服务留空）
   - **模型名称**: 如"gpt-4-turbo"、"claude-3-sonnet-20241022"
4. **验证连接**并保存配置

### 支持的LLM服务

| 服务类型 | 示例配置 | 备注 |
|---------|---------|------|
| **OpenAI官方** | Base URL留空，模型: gpt-4-turbo | 使用官方API |
| **Anthropic Claude** | Base URL: https://api.anthropic.com, 模型: claude-3-sonnet-20241022 | 需要Anthropic API密钥 |
| **兼容OpenAI服务** | Base URL: 服务地址, 模型: 对应模型名 | 如DeepSeek、智谱AI等 |
| **本地Ollama** | Base URL: http://localhost:11434, 模型: llama2 | 需要本地运行Ollama |

### MCP搜索工具配置（可选）

1. 进入**设置页面** → **MCP服务器**标签页
2. 添加MCP服务器配置
3. 推荐使用 `trends-hub` MCP，配置如下：

```json
{
  "mcpServers": {
    "trends-hub": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-trends-hub@1.6.2"
      ]
    }
  }
}
```

## 📱 功能模块

### 1. 仪表板 (Dashboard)
- 项目概览和统计信息
- 最近活动记录
- 快速操作入口

### 2. 项目管理 (Projects)
- 创建、编辑、删除项目
- 项目分类和标签管理
- 项目关联的分析和文档

### 3. 智能分析 (Analysis)
- **市场趋势分析**: 分析行业趋势、市场机会
- **竞品分析**: 分析竞争对手产品和策略
- **消费者洞察**: 分析目标用户特征和需求
- **原料研究**: 分析食品原料特性和应用

### 4. 产品创新 (Innovation)
- AI生成创新产品概念
- 创新评分和评价
- 创新概念管理

### 5. 文档管理 (Documents)
- 智能文档生成
- 支持模板：产品简报、市场报告、产品规格书
- 导出格式：Markdown、PDF、Word

### 6. 历史记录 (History)
- 自动记录所有分析操作
- 按时间、类型筛选
- 快速查看历史结果

### 7. 收藏夹 (Favorites)
- 收藏重要的分析和创新
- 文件夹分类管理
- 快速访问收藏内容

### 8. 设置 (Settings)
- LLM提供商管理
- MCP服务器配置
- 数据导入导出
- 系统配置

## 🗂️ 项目结构

```
Product_Manager_Assistant/
├── backend/                    # 后端应用
│   ├── app/
│   │   ├── api/              # API路由
│   │   │   ├── analysis.py          # 分析API
│   │   │   ├── config.py           # 配置API
│   │   │   ├── documents.py        # 文档API
│   │   │   ├── innovation.py       # 创新API
│   │   │   ├── langchain_analysis.py  # LangChain分析API
│   │   │   ├── langchain_config.py    # LangChain配置API
│   │   │   └── ...其他API文件
│   │   ├── services/         # 业务逻辑服务
│   │   │   ├── langchain_analysis_service.py    # LangChain分析服务
│   │   │   ├── langchain_config_service.py      # LangChain配置服务
│   │   │   ├── langchain_integration_service.py # LangChain集成服务
│   │   │   └── ...其他服务文件
│   │   ├── models/          # 数据模型
│   │   ├── schemas/         # Pydantic模式
│   │   ├── core/            # 核心配置
│   │   └── main.py          # 应用入口
│   ├── requirements.txt     # Python依赖
│   └── scripts/            # 数据库脚本
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── components/     # React组件
│   │   │   ├── analysis/          # 分析相关组件
│   │   │   ├── Button.tsx         # 按钮组件
│   │   │   ├── Modal.tsx          # 模态框组件
│   │   │   └── ...其他组件
│   │   ├── pages/          # 页面组件
│   │   │   ├── DashboardPage.tsx  # 仪表板页面
│   │   │   ├── AnalysisPage.tsx   # 分析页面
│   │   │   └── ...其他页面
│   │   ├── services/       # API服务层
│   │   ├── stores/         # 状态管理
│   │   ├── types/          # TypeScript类型定义
│   │   ├── hooks/          # React Hooks
│   │   └── utils/          # 工具函数
│   ├── package.json        # Node.js依赖
│   └── vite.config.ts      # Vite配置
├── data/                   # 数据目录
│   ├── database.db        # SQLite数据库
│   └── exports/           # 导出文件
├── docs/                  # 文档目录
│   ├── USER_GUIDE.md      # 用户手册
│   ├── LANGCHAIN_MIGRATION_GUIDE.md  # LangChain迁移指南
│   └── ERROR_HANDLING.md  # 错误处理指南
├── logs/                  # 日志目录
└── start.bat/start.sh     # 启动脚本
```

## 🔧 开发指南

### 后端开发

后端基于FastAPI和LangChain，遵循以下架构：

1. **API层** (`app/api/`): 定义RESTful API端点
2. **服务层** (`app/services/`): 实现业务逻辑
3. **数据层** (`app/models/`): 定义数据库模型
4. **模式层** (`app/schemas/`): 定义请求/响应数据结构

### 前端开发

前端基于React + TypeScript，采用现代化开发实践：

1. **组件化开发**: 使用函数组件和Hooks
2. **类型安全**: 全面的TypeScript类型定义
3. **状态管理**: Zustand + React Query组合
4. **样式系统**: TailwindCSS实用类

### 数据库操作

```python
# 示例：创建新项目
from app.models.database import SessionLocal
from app.models.project import Project

def create_project(name: str, description: str):
    db = SessionLocal()
    try:
        project = Project(name=name, description=description)
        db.add(project)
        db.commit()
        db.refresh(project)
        return project
    finally:
        db.close()
```

## 📚 详细文档

### 核心文档
- **[用户手册](docs/USER_GUIDE.md)** - 完整的使用指南和配置说明
- **[LangChain重构指南](docs/LANGCHAIN_MIGRATION_GUIDE.md)** - 架构重构说明
- **[错误处理指南](docs/ERROR_HANDLING.md)** - 前端错误处理机制

### API文档
启动后端服务后访问：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 服务层文档
- **[后端服务文档](backend/app/services/README.md)** - 详细的服务层实现说明

## 🔒 安全特性

### 数据加密
- API密钥使用Fernet对称加密存储
- 配置文件权限控制
- 数据库本地存储，不上传云端

### 访问控制
- 本地运行，无需网络访问
- CORS严格配置
- 输入验证和清理

### 备份策略
- 定期导出项目数据
- 数据库文件备份
- 配置文件版本控制

## 🐛 故障排除

### 常见问题

#### 1. 启动脚本执行失败
**Windows用户:**
- 以管理员身份运行命令提示符
- 检查Python和Node.js是否已安装并添加到PATH

**Linux/macOS用户:**
```bash
# 确保脚本有执行权限
chmod +x start.sh stop.sh

# 检查Python版本
python --version  # 需要3.10+
```

#### 2. API连接失败
检查步骤：
1. 确认后端服务正在运行 (`http://localhost:8000`)
2. 检查前端代理配置 (`frontend/vite.config.ts`)
3. 验证网络连接和防火墙设置

#### 3. LLM服务配置错误
1. 确认API密钥正确
2. 检查Base URL格式
3. 验证模型名称是否支持
4. 测试网络连接性

#### 4. 数据库错误
```bash
# 重新初始化数据库
cd backend
python -c "from app.models.database import init_db; init_db()"
```

### 日志查看
- **后端日志**: `logs/backend.log`
- **前端控制台**: 浏览器开发者工具
- **系统日志**: 查看启动脚本输出

## 📦 数据管理

### 导入导出
- **单个项目导出**: 导出完整项目数据（JSON格式）
- **批量导出**: 导出所有项目（ZIP格式）
- **数据导入**: 导入项目数据，支持预览和验证

### 备份建议
1. 定期导出重要项目
2. 备份 `data/database.db` 文件
3. 备份 `data/config.json` 配置文件

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

### 开发流程
1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

### 代码规范
- 遵循现有代码风格
- 添加适当的类型注解
- 编写清晰的提交信息
- 更新相关文档

## 📄 许可证

MIT License

## 📞 支持与反馈

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue
- 查看详细文档
- 参考故障排除指南

---

**提示**: 首次使用请务必配置至少一个LLM提供商，否则AI分析功能将无法使用。

**版本**: 2.0.0 (LangChain Enhanced)
**最后更新**: 2025年12月