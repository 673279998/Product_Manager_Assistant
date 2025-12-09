# LangChain框架重构指南

## 概述

本项目已完全重构为基于LangChain框架的架构，弃用了原有的OpenAI/Anthropic SDK直接调用方式，改用LangChain统一接口。新架构提供了更强的扩展性、更好的工具集成和更灵活的链式处理能力。

## 🚀 重构特性

### 核心改进

1. **统一的LLM接口**
   - 支持OpenAI、Anthropic、Ollama和OpenAI兼容API
   - 通过LangChain统一调用接口
   - 自动重试和错误处理

2. **增强的MCP集成**
   - MCP工具转换为LangChain BaseTool
   - 支持Agent自主调用MCP工具
   - 更好的工具发现和管理

3. **结构化输出**
   - 使用Pydantic模型定义输出结构
   - 自动JSON解析和验证
   - 类型安全的结果处理

4. **链式处理架构**
   - 可重用的分析链
   - 复杂工作流编排
   - 模块化组件设计

5. **智能Agent系统**
   - 自主分析能力
   - 工具调用推理
   - 多步骤任务执行

## 📁 新架构文件结构

```
backend/app/services/
├── langchain_llm_service.py      # LangChain LLM服务
├── langchain_mcp_service.py      # LangChain MCP服务
├── langchain_search_service.py    # 增强搜索服务
├── langchain_analysis_service.py   # 分析链服务
├── langchain_config_service.py    # 配置管理
└── langchain_integration_service.py # 主集成服务

backend/app/api/
├── langchain_config.py          # LangChain配置API
└── langchain_analysis.py        # LangChain分析API
```

## 🔧 配置迁移

### 1. 新的依赖包

更新 `requirements.txt`：
```bash
# LangChain核心包
langchain
langchain-core
langchain-openai
langchain-anthropic
langchain-community

# 搜索增强
duckduckgo-search
wikipedia

# 数据处理
numpy
pandas
```

### 2. 配置格式更新

新的配置结构支持更多LangChain特定选项：

```json
{
  "llm_providers": {
    "gpt-4": {
      "api_key": "sk-...",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4",
      "api_type": "openai",
      "enabled": true,
      "temperature": 0.7,
      "max_tokens": 2000,
      "timeout": 60
    }
  },
  "search_providers": {
    "duckduckgo": {"enabled": true},
    "wikipedia": {"enabled": true},
    "serpapi": {"enabled": false, "api_key": ""},
    "tavily": {"enabled": false, "api_key": ""}
  },
  "langchain_settings": {
    "enable_agents": true,
    "enable_structured_outputs": true,
    "enable_retrieval_qa": true,
    "default_temperature": 0.7,
    "max_iterations": 3,
    "verbose_logging": false
  }
}
```

## 🌐 API端点更新

### 新增LangChain API

#### 配置管理
```
GET    /api/langchain/config/llm              # 获取LLM提供商
POST   /api/langchain/config/llm              # 添加LLM提供商
DELETE /api/langchain/config/llm/{name}       # 删除LLM提供商
POST   /api/langchain/config/llm/{name}/test # 测试LLM提供商

GET    /api/langchain/config/search           # 获取搜索提供商
POST   /api/langchain/config/search/{name}    # 更新搜索提供商

GET    /api/langchain/config/settings         # 获取LangChain设置
POST   /api/langchain/config/settings         # 更新LangChain设置

GET    /api/langchain/config/health           # 服务健康检查
POST   /api/langchain/config/reinitialize     # 重新初始化服务

GET    /api/langchain/config/mcp              # 获取MCP服务器
POST   /api/langchain/config/mcp              # 添加MCP服务器
GET    /api/langchain/config/mcp/tools        # 获取MCP工具
```

#### 增强分析
```
POST /api/langchain/analysis/market-trends    # 市场趋势分析
POST /api/langchain/analysis/competitor      # 竞品分析
POST /api/langchain/analysis/consumer-insights # 消费者洞察
POST /api/langchain/analysis/ingredient       # 成分分析
POST /api/langchain/analysis/comprehensive    # 综合分析
```

### 向后兼容

原有API端点保持不变，确保现有前端应用继续工作：
- `/api/config/*` - 原有配置API
- `/api/analysis/*` - 原有分析API

## 🔍 使用示例

### 1. 基础LLM调用

```python
from app.services.langchain_integration_service import get_langchain_integration_service

# 获取集成服务
integration_service = get_langchain_integration_service()
await integration_service.initialize()

# 获取LLM服务
llm_service = integration_service.get_llm_service()

# 基础文本生成
response = await llm_service.generate(
    prompt="分析食品行业趋势",
    provider_name="gpt-4",
    temperature=0.7
)

# 结构化输出
result = await llm_service.generate_structured(
    prompt="创建市场分析报告",
    provider_name="gpt-4",
    output_schema={
        "type": "object",
        "properties": {
            "trends": {"type": "array"},
            "opportunities": {"type": "array"}
        }
    }
)
```

### 2. 增强搜索

```python
# 获取搜索服务
search_service = integration_service.get_search_service()

# 多源搜索
results = await search_service.search(
    query="健康零食市场",
    provider="all",  # 使用所有可用提供商
    num_results=10
)

# 格式化结果用于LLM
formatted = search_service.format_results_for_llm(results)
```

### 3. Agent分析

```python
# 获取分析服务
analysis_service = integration_service.get_analysis_service()

# 使用Agent进行自主分析
result = await analysis_service.analyze_competitor_advanced(
    competitor_name="三只松鼠",
    llm_provider="gpt-4",
    use_agent=True  # 启用Agent模式
)
```

### 4. 链式处理

```python
# 创建可重用的分析链
chain = analysis_service._build_analysis_chain(
    provider_name="gpt-4",
    prompt_template="分析主题：{input}\n\n上下文：{context}",
    output_model=MarketTrendsAnalysis
)

# 执行链
result = await chain.ainvoke({
    "input": "2025年食品趋势",
    "context": search_results
})
```

## 🧪 测试验证

运行集成测试脚本：

```bash
cd backend
python test_langchain_integration.py
```

测试覆盖：
- ✅ 配置服务功能
- ✅ LLM服务集成
- ✅ 搜索服务能力
- ✅ MCP工具连接
- ✅ 分析服务完整性
- ✅ API端点可用性
- ✅ 服务健康状态

## 📊 性能优化

### 1. 连接池管理
- 自动重用LLM连接
- MCP服务器连接复用
- 异步并发处理

### 2. 缓存策略
- 分析结果缓存
- 搜索结果缓存
- 工具定义缓存

### 3. 错误恢复
- 自动重试机制
- 降级策略
- 熔断保护

## 🔄 迁移步骤

### 第一阶段：基础迁移
1. 更新依赖包：`pip install -r requirements.txt`
2. 测试配置服务
3. 验证LLM连接
4. 确认搜索功能

### 第二阶段：API集成
1. 部署新的API端点
2. 测试LangChain分析功能
3. 验证向后兼容性
4. 性能基准测试

### 第三阶段：全面切换
1. 前端集成新API
2. 监控系统稳定性
3. 逐步弃用旧API
4. 文档更新

## 🛠️ 故障排除

### 常见问题

1. **LangChain服务初始化失败**
   ```
   错误：Failed to initialize LangChain services
   解决：检查配置文件格式和API密钥
   ```

2. **MCP工具无法加载**
   ```
   错误：No MCP tools available
   解决：确认MCP服务器已安装和配置
   ```

3. **结构化输出解析失败**
   ```
   错误：JSON decode error
   解决：检查LLM提供商是否支持结构化输出
   ```

4. **Agent执行超时**
   ```
   错误：Agent execution timeout
   解决：调整max_iterations设置或检查网络连接
   ```

### 调试模式

启用详细日志：
```python
# 在配置中设置
"langchain_settings": {
    "verbose_logging": true
}
```

### 健康检查

定期检查服务状态：
```bash
curl http://localhost:8000/api/langchain/config/health
```

## 📈 未来扩展

### 计划功能
1. **多模态支持** - 图像、音频处理
2. **记忆系统** - 长期对话记忆
3. **工作流引擎** - 可视化流程设计
4. **插件市场** - 第三方工具集成
5. **分布式部署** - 微服务架构

### 扩展接口
- 自定义LLM提供商
- 新的搜索工具
- 自定义分析链
- 专用Agent模板

## 📚 参考资料

- [LangChain官方文档](https://python.langchain.com/)
- [LangChain集成指南](https://python.langchain.com/docs/integrations/)
- [MCP协议规范](https://modelcontextprotocol.io/)
- [FastAPI文档](https://fastapi.tiangolo.com/)

---

**重要提醒**：
- 新架构完全向后兼容
- 建议新功能使用LangChain API
- 原有配置会自动迁移
- 定期运行测试脚本验证功能
