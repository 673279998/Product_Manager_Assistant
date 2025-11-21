# 文档索引

食品产品经理助手完整文档导航。

## 📚 快速导航

### 新用户入门

1. **[README.md](README.md)** - 项目概述和基本介绍
   - 功能特性
   - 技术栈
   - 快速开始
   - 项目结构

2. **[QUICKSTART.md](QUICKSTART.md)** - 5分钟快速入门指南
   - 安装和启动
   - 首次配置
   - 创建第一个项目
   - 常见问题

### 配置和部署

3. **[CONFIGURATION.md](CONFIGURATION.md)** - 详细配置指南
   - LLM提供商配置
   - 搜索服务配置
   - MCP服务器配置
   - 高级配置选项

3.1. **[MCP_FAQ.md](MCP_FAQ.md)** - MCP配置常见问题
   - MCP基础概念
   - 配置方式详解
   - 故障排查
   - 安全问题

3.2. **[WINDOWS_GUIDE.md](WINDOWS_GUIDE.md)** - Windows使用指南
   - 中文乱码解决
   - 权限问题
   - 性能优化
   - 常见问题

4. **[DEPLOYMENT.md](DEPLOYMENT.md)** - 部署和运维指南
   - 本地开发部署
   - 生产环境部署
   - Docker部署
   - 性能优化
   - 故障排查

5. **[.env.example](.env.example)** - 环境变量配置示例
   - 后端配置
   - LLM配置
   - 搜索配置
   - 安全配置

### API和开发

6. **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - 完整API参考
   - 所有API端点
   - 请求/响应格式
   - 错误代码
   - 使用示例

7. **[CONTRIBUTING.md](CONTRIBUTING.md)** - 贡献指南
   - 如何贡献
   - 代码规范
   - 开发流程
   - Pull Request流程

### 版本和更新

8. **[CHANGELOG.md](CHANGELOG.md)** - 更新日志
   - 版本历史
   - 新增功能
   - Bug修复
   - 已知问题

## 📖 按主题分类

### 安装和启动

- [README.md - 快速开始](README.md#快速开始)
- [QUICKSTART.md - 第一步：安装和启动](QUICKSTART.md#第一步安装和启动)
- [DEPLOYMENT.md - 本地开发部署](DEPLOYMENT.md#本地开发部署)

**启动脚本:**
- `start.sh` - Linux/macOS启动脚本
- `start.bat` - Windows启动脚本
- `stop.sh` - Linux/macOS停止脚本
- `stop.bat` - Windows停止脚本

### 配置管理

- [CONFIGURATION.md - LLM提供商配置](CONFIGURATION.md#llm提供商配置)
- [CONFIGURATION.md - 搜索服务配置](CONFIGURATION.md#搜索服务配置)
- [CONFIGURATION.md - MCP服务器配置](CONFIGURATION.md#mcp服务器配置)
- [QUICKSTART.md - 第二步：首次配置](QUICKSTART.md#第二步首次配置)

### 功能使用

- [QUICKSTART.md - 第三步：创建第一个项目](QUICKSTART.md#第三步创建第一个项目)
- [QUICKSTART.md - 第四步：探索更多功能](QUICKSTART.md#第四步探索更多功能)
- [README.md - 功能特性](README.md#功能特性)

### API开发

- [API_DOCUMENTATION.md - 配置管理API](API_DOCUMENTATION.md#1-配置管理-api)
- [API_DOCUMENTATION.md - 项目管理API](API_DOCUMENTATION.md#2-项目管理-api)
- [API_DOCUMENTATION.md - 分析服务API](API_DOCUMENTATION.md#3-分析服务-api)
- [API_DOCUMENTATION.md - 创新建议API](API_DOCUMENTATION.md#4-创新建议-api)
- [API_DOCUMENTATION.md - 文档生成API](API_DOCUMENTATION.md#5-文档生成-api)

### 部署和运维

- [DEPLOYMENT.md - 生产环境部署](DEPLOYMENT.md#生产环境部署)
- [DEPLOYMENT.md - Docker部署](DEPLOYMENT.md#docker部署)
- [DEPLOYMENT.md - 性能优化](DEPLOYMENT.md#性能优化)
- [DEPLOYMENT.md - 备份策略](DEPLOYMENT.md#备份策略)
- [DEPLOYMENT.md - 监控和日志](DEPLOYMENT.md#监控和日志)

### 故障排查

- [DEPLOYMENT.md - 故障排查](DEPLOYMENT.md#故障排查)
- [QUICKSTART.md - 常见问题](QUICKSTART.md#常见问题)
- [README.md - 常见问题](README.md#常见问题)

### 贡献和开发

- [CONTRIBUTING.md - 如何贡献](CONTRIBUTING.md#如何贡献)
- [CONTRIBUTING.md - 代码规范](CONTRIBUTING.md#代码规范)
- [CONTRIBUTING.md - 开发指南](CONTRIBUTING.md#开发指南)

## 🎯 按角色分类

### 普通用户

**必读:**
1. [README.md](README.md) - 了解项目
2. [QUICKSTART.md](QUICKSTART.md) - 快速上手
3. [CONFIGURATION.md](CONFIGURATION.md) - 配置应用

**可选:**
- [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - 了解API
- [CHANGELOG.md](CHANGELOG.md) - 查看更新

### 系统管理员

**必读:**
1. [DEPLOYMENT.md](DEPLOYMENT.md) - 部署应用
2. [CONFIGURATION.md](CONFIGURATION.md) - 配置管理
3. [.env.example](.env.example) - 环境变量

**可选:**
- [DEPLOYMENT.md - 性能优化](DEPLOYMENT.md#性能优化)
- [DEPLOYMENT.md - 备份策略](DEPLOYMENT.md#备份策略)
- [DEPLOYMENT.md - 监控和日志](DEPLOYMENT.md#监控和日志)

### 开发者

**必读:**
1. [CONTRIBUTING.md](CONTRIBUTING.md) - 贡献指南
2. [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API参考
3. [README.md - 项目结构](README.md#项目结构)

**可选:**
- [CHANGELOG.md](CHANGELOG.md) - 版本历史
- [DEPLOYMENT.md - 开发环境](DEPLOYMENT.md#本地开发部署)

## 📝 文档维护

### 文档更新原则

1. **及时性**: 代码更改时同步更新文档
2. **准确性**: 确保文档内容准确无误
3. **完整性**: 覆盖所有重要功能和配置
4. **易读性**: 使用清晰的语言和示例

### 文档贡献

欢迎改进文档！请参考[CONTRIBUTING.md](CONTRIBUTING.md#文档贡献)。

## 🔗 外部资源

### 技术文档

- [FastAPI文档](https://fastapi.tiangolo.com/)
- [React文档](https://react.dev/)
- [TypeScript文档](https://www.typescriptlang.org/docs/)
- [TailwindCSS文档](https://tailwindcss.com/docs)
- [MCP文档](https://modelcontextprotocol.io/)

### API提供商

- [OpenAI API文档](https://platform.openai.com/docs)
- [Anthropic API文档](https://docs.anthropic.com/)
- [SerpAPI文档](https://serpapi.com/docs)
- [Tavily API文档](https://docs.tavily.com/)

### 工具和库

- [SQLAlchemy文档](https://docs.sqlalchemy.org/)
- [Zustand文档](https://docs.pmnd.rs/zustand/)
- [React Query文档](https://tanstack.com/query/latest)
- [Vite文档](https://vitejs.dev/)

## 📞 获取帮助

### 文档问题

如果文档有任何问题：
1. 检查是否有更新版本
2. 在[Issues](https://github.com/your-repo/issues)搜索
3. 提交新的Issue或PR

### 技术支持

- 📖 查看相关文档
- 💬 在[Discussions](https://github.com/your-repo/discussions)提问
- 🐛 在[Issues](https://github.com/your-repo/issues)报告问题

## 📊 文档统计

- **总文档数**: 9个主要文档
- **总字数**: 约50,000字
- **语言**: 简体中文
- **最后更新**: 2025-11-21

## ✅ 文档检查清单

使用此检查清单确保您已阅读必要的文档：

### 新用户
- [ ] 阅读README.md
- [ ] 完成QUICKSTART.md
- [ ] 配置LLM提供商
- [ ] 创建第一个项目
- [ ] 进行第一次分析

### 部署人员
- [ ] 阅读DEPLOYMENT.md
- [ ] 配置环境变量
- [ ] 设置生产环境
- [ ] 配置备份策略
- [ ] 设置监控

### 开发者
- [ ] 阅读CONTRIBUTING.md
- [ ] 设置开发环境
- [ ] 了解代码规范
- [ ] 阅读API文档
- [ ] 运行测试

---

**文档版本**: 1.0.0  
**最后更新**: 2025-11-21  
**维护者**: 项目团队
