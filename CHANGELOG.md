# 更新日志

本文档记录食品产品经理助手的所有重要更改。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [未发布]

### 计划功能
- 数据可视化图表
- 批量分析功能
- 团队协作功能
- 云同步支持
- 移动端适配

## [1.0.0] - 2025-11-21

### 新增

#### 核心功能
- ✨ 多LLM提供商支持（OpenAI、Anthropic及兼容服务）
- ✨ 智能搜索集成（MCP、SerpAPI、Tavily）
- ✨ 市场趋势分析功能
- ✨ 竞品智能分析
- ✨ 消费者洞察分析
- ✨ 成分研究助手
- ✨ 产品创新建议生成
- ✨ 文档自动生成（产品简报、市场报告、规格书）
- ✨ 项目管理功能
- ✨ 历史记录和收藏管理

#### 技术特性
- 🔒 API密钥加密存储
- 💾 本地SQLite数据库
- 🚀 React + TypeScript前端
- ⚡ FastAPI异步后端
- 🔌 MCP (Model Context Protocol) 集成
- 📦 完整的数据导入导出功能

#### 用户体验
- 🎨 现代化UI设计（TailwindCSS）
- 📱 响应式布局
- ⚡ 虚拟滚动优化长列表
- 🔄 React Query智能缓存
- 🎯 错误边界和友好错误提示
- 📝 Markdown编辑器

#### 文档和工具
- 📖 完整的中文文档
- 🚀 一键启动脚本（Windows/Linux/macOS）
- ⚙️ 详细的配置指南
- 🔧 API交互式文档（Swagger/ReDoc）
- 📋 快速入门指南
- 🚢 部署指南

### 修复
- 修复了启动应用后显示多个 "canceled" 错误提示的问题
- 优化了历史记录详情页面的展示，不再跳转到分析工具页面
- 修复了 LLM 提供商数据格式问题，解决提供商名称显示为索引的问题
- 修复了搜索提供商手动选择功能
- 修复了 MCP 服务器选择功能

### 技术栈

#### 后端
- Python 3.10+
- FastAPI 0.104+
- SQLAlchemy 2.0+
- OpenAI SDK 1.3+
- Anthropic SDK 0.7+
- MCP Python SDK 0.1+
- Cryptography 41.0+

#### 前端
- React 18
- TypeScript 5
- Vite 5
- TailwindCSS 3
- React Router 6
- Zustand 4
- React Query 5
- Axios 1

#### 开发工具
- ESLint
- Prettier
- Git

### 数据库结构

#### 表
- `projects` - 产品项目
- `analyses` - 分析记录
- `innovations` - 创新建议
- `documents` - 生成的文档
- `history` - 历史记录
- `favorites` - 收藏项
- `favorite_folders` - 收藏夹

#### 索引优化
- 项目表：name, status, created_at
- 分析表：project_id, type, created_at
- 历史表：action_type, created_at
- 收藏表：folder_id, item_type

### API端点

#### 配置管理
- `GET/POST/PUT /api/config/llm` - LLM提供商配置
- `POST /api/config/llm/validate` - 验证LLM连接
- `GET/POST /api/config/search` - 搜索配置
- `GET/POST /api/config/mcp` - MCP服务器配置
- `GET /api/config/mcp/tools` - MCP工具列表

#### 项目管理
- `GET /api/projects` - 获取所有项目
- `POST /api/projects` - 创建项目
- `GET /api/projects/{id}` - 获取项目详情
- `PUT /api/projects/{id}` - 更新项目
- `DELETE /api/projects/{id}` - 删除项目

#### 分析服务
- `POST /api/analysis/market-trends` - 市场趋势分析
- `POST /api/analysis/competitor` - 竞品分析
- `POST /api/analysis/consumer-insights` - 消费者洞察
- `POST /api/analysis/ingredient` - 成分研究

#### 创新建议
- `POST /api/innovation/generate` - 生成创新建议
- `POST /api/innovation/{id}/rate` - 评分创新建议

#### 文档生成
- `GET /api/documents/templates` - 获取文档模板
- `POST /api/documents/generate` - 生成文档
- `POST /api/documents/export` - 导出文档

#### 历史和收藏
- `GET /api/history` - 获取历史记录
- `POST /api/favorites` - 添加收藏
- `GET /api/favorites` - 获取收藏列表
- `DELETE /api/favorites/{id}` - 删除收藏
- `POST /api/favorites/folders` - 创建收藏夹

#### 数据导入导出
- `POST /api/export/project/{id}` - 导出单个项目
- `POST /api/export/all` - 导出所有项目
- `POST /api/import` - 导入项目数据

### 性能优化

- ⚡ 数据库查询索引优化
- 🔄 React Query智能缓存
- 📦 代码分割和懒加载
- 🎯 虚拟滚动处理长列表
- 🗜️ Gzip压缩
- ⏱️ 防抖和节流

### 安全特性

- 🔐 Fernet对称加密存储API密钥
- 🔒 本地数据存储，不上传云端
- 🛡️ 输入验证和XSS防护
- 📝 详细的错误日志
- 🔑 配置文件权限控制

### 已知问题

- Windows下某些MCP服务器可能需要管理员权限
- 大量数据时SQLite性能有限（建议迁移到PostgreSQL）
- 某些LLM提供商可能有速率限制

### 兼容性

#### 操作系统
- ✅ Windows 10+
- ✅ macOS 10.15+
- ✅ Linux (Ubuntu 20.04+, Debian 10+, CentOS 8+)

#### 浏览器
- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+

#### Python版本
- ✅ Python 3.10
- ✅ Python 3.11
- ✅ Python 3.12

#### Node.js版本
- ✅ Node.js 18
- ✅ Node.js 20
- ✅ Node.js 21

## 贡献者

感谢所有为本项目做出贡献的开发者！

## 支持

如有问题或建议，请：
1. 查看[文档](README.md)
2. 搜索[已有Issues](https://github.com/your-repo/issues)
3. 提交新的Issue

---

**版本说明:**
- **主版本号**: 不兼容的API修改
- **次版本号**: 向下兼容的功能性新增
- **修订号**: 向下兼容的问题修正

[未发布]: https://github.com/your-repo/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/your-repo/releases/tag/v1.0.0
