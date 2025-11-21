# MCP配置常见问题

关于MCP（Model Context Protocol）配置的常见问题解答。

## 基础概念

### Q1: 什么是MCP？

MCP（Model Context Protocol）是一个开放协议，允许应用程序与外部工具和服务进行标准化通信。在本应用中，我们使用MCP来集成各种搜索服务。

### Q2: MCP配置存储在哪里？

**所有MCP配置（包括API密钥）都存储在后端的加密配置文件中。**

- **存储位置**: `data/config.json`
- **加密方式**: Fernet对称加密
- **前端角色**: 只负责UI展示和配置提交，不存储任何敏感信息

**配置流程：**
```
用户在前端填写配置
    ↓
前端通过API发送到后端
    ↓
后端加密API密钥
    ↓
存储到 data/config.json
    ↓
后端启动MCP服务器时读取
```

### Q3: 应用支持哪些MCP服务器？

**应用支持任何符合MCP协议的服务器**，不限于特定服务。

**常用的MCP搜索服务器：**

| 服务器 | 需要API密钥 | 特点 |
|--------|------------|------|
| SearXNG Simple | ❌ 不需要 | 免费、隐私友好、聚合多个搜索引擎 |
| Brave Search | ✅ 需要 | 高质量搜索结果 |
| Exa Search | ✅ 需要 | AI优化的搜索 |
| Google Search | ✅ 需要 | 需要API密钥和CSE ID |
| Tavily MCP | ✅ 需要 | 专为AI优化 |
| 自定义MCP | 视情况而定 | 任何符合MCP协议的服务器 |

## 配置方式

### Q4: 如何配置MCP服务器？

**推荐方式：应用内配置**

1. 启动应用
2. 进入"设置"页面
3. 找到"MCP服务器配置"区域
4. 点击"添加MCP服务器"
5. 填写配置信息：
   - 服务器名称
   - 命令（如 `uvx` 或 `npx`）
   - 参数数组
   - 环境变量（包括API密钥）
6. 保存配置

**示例配置（Brave Search）：**
```json
{
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "your-api-key-here"
      },
      "enabled": true
    }
  }
}
```

### Q5: 可以使用环境变量配置MCP吗？

可以，但**不推荐**。

**环境变量方式（不推荐）：**
- 在 `.env` 文件中设置
- 优先级低于应用内配置
- 不加密，安全性较低
- 仅适合开发环境

**应用内配置方式（推荐）：**
- 通过设置页面配置
- 加密存储，更安全
- 易于管理和修改
- 适合生产环境

### Q6: 为什么.env.example中只列出了Brave和Exa的API密钥？

`.env.example`中的示例**仅供参考**，不是完整列表。

**原因：**
1. 这些是最常用的需要API密钥的MCP服务器
2. 作为示例展示如何配置环境变量
3. 实际上可以为任何MCP服务器添加环境变量

**您可以添加任何MCP服务器的环境变量：**
```bash
# .env 文件
BRAVE_API_KEY=your-brave-key
EXA_API_KEY=your-exa-key
GOOGLE_API_KEY=your-google-key
GOOGLE_CSE_ID=your-cse-id
TAVILY_API_KEY=your-tavily-key
YOUR_CUSTOM_MCP_KEY=your-custom-key
```

但再次强调：**推荐使用应用内配置，而不是环境变量。**

## 使用问题

### Q7: 不配置任何MCP服务器可以使用吗？

**可以！** 应用默认使用**SearXNG Simple MCP**，无需API密钥。

**默认配置：**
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

**要求：**
- 安装 `uv`: `pip install uv`
- 网络连接正常

### Q8: 可以同时配置多个MCP服务器吗？

**可以！** 应用支持配置多个MCP服务器。

**示例：**
```json
{
  "mcpServers": {
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": ["--from", "iflow-mcp_searxng-simple-mcp", "searxng-simple-mcp"],
      "enabled": true
    },
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "your-api-key"
      },
      "enabled": true
    },
    "exa-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-exa"],
      "env": {
        "EXA_API_KEY": "your-api-key"
      },
      "enabled": false
    }
  }
}
```

系统会自动选择启用的服务器进行搜索。

### Q9: 如何知道MCP服务器是否配置成功？

**方法1：查看MCP工具列表**
- 访问: http://localhost:8000/api/config/mcp/tools
- 应该能看到可用的MCP工具列表

**方法2：进行一次搜索测试**
- 在分析工具页面进行市场趋势分析
- 如果能返回搜索结果，说明配置成功

**方法3：查看后端日志**
```bash
# 查看日志
tail -f logs/backend.log

# 应该能看到MCP服务器启动信息
```

### Q10: MCP服务器启动失败怎么办？

**常见原因和解决方法：**

**1. 未安装必要工具**
```bash
# 对于Python MCP服务器
pip install uv

# 对于Node.js MCP服务器（npx随Node.js安装）
node --version  # 检查Node.js是否安装
```

**2. API密钥无效**
- 检查API密钥是否正确
- 检查API密钥是否有权限
- 检查API账户是否有余额

**3. 网络问题**
- 检查网络连接
- 检查防火墙设置
- 尝试使用代理

**4. 命令或参数错误**
- 检查命令是否正确（`uvx` vs `npx`）
- 检查参数数组格式
- 参考官方文档

**5. 查看详细错误信息**
```bash
# 查看后端日志
cat logs/backend.log | grep -i "mcp"
```

## 高级问题

### Q11: 如何添加自定义MCP服务器？

**步骤：**

1. **确保您的MCP服务器符合MCP协议**
2. **确定启动命令和参数**
3. **在应用中配置**

**示例（自定义Python MCP服务器）：**
```json
{
  "mcpServers": {
    "my-custom-mcp": {
      "command": "uvx",
      "args": ["--from", "my-mcp-package", "my-mcp-command"],
      "env": {
        "MY_API_KEY": "your-api-key",
        "MY_CONFIG": "value"
      },
      "enabled": true
    }
  }
}
```

**示例（本地MCP服务器）：**
```json
{
  "mcpServers": {
    "local-mcp": {
      "command": "python",
      "args": ["/path/to/your/mcp_server.py"],
      "env": {
        "CONFIG_PATH": "/path/to/config"
      },
      "enabled": true
    }
  }
}
```

### Q12: MCP配置可以导出和导入吗？

**可以！** MCP配置包含在项目导出中。

**导出：**
1. 进入设置页面
2. 点击"导出所有项目"
3. MCP配置会包含在导出文件中

**导入：**
1. 进入设置页面
2. 点击"导入数据"
3. 选择之前导出的文件
4. MCP配置会自动恢复

**注意：** API密钥在导出时保持加密状态。

### Q13: 如何在生产环境中管理MCP配置？

**最佳实践：**

1. **使用应用内配置**
   - 不要使用环境变量
   - 所有配置通过设置页面管理

2. **定期备份配置**
   ```bash
   # 备份配置文件
   cp data/config.json data/config.json.backup
   ```

3. **使用版本控制（不包含敏感信息）**
   ```bash
   # .gitignore 应包含
   data/config.json
   .env
   ```

4. **文档化您的MCP配置**
   - 记录使用的MCP服务器
   - 记录API密钥来源
   - 记录配置更改历史

5. **监控MCP服务器状态**
   - 定期检查MCP工具列表
   - 监控搜索功能是否正常
   - 查看后端日志

### Q14: MCP配置会影响性能吗？

**影响因素：**

1. **MCP服务器数量**
   - 启用多个服务器会增加启动时间
   - 建议只启用需要的服务器

2. **网络延迟**
   - 远程MCP服务器会有网络延迟
   - 本地MCP服务器响应更快

3. **API速率限制**
   - 某些服务有速率限制
   - 建议配置多个服务器作为备份

**优化建议：**
- 优先使用无需API密钥的服务器（如SearXNG）
- 禁用不使用的MCP服务器
- 配置合理的超时时间

## 安全问题

### Q15: MCP API密钥安全吗？

**是的，非常安全。**

**安全措施：**

1. **加密存储**
   - 使用Fernet对称加密
   - 密钥基于机器特征生成
   - 无法直接读取

2. **不在前端存储**
   - 前端只负责UI
   - 敏感信息只在后端

3. **不在日志中输出**
   - API密钥不会出现在日志中
   - 错误信息不包含敏感数据

4. **文件权限控制**
   ```bash
   # 设置适当的文件权限
   chmod 600 data/config.json
   ```

### Q16: 如何更换MCP API密钥？

**步骤：**

1. 进入设置页面
2. 找到对应的MCP服务器配置
3. 点击"编辑"
4. 更新API密钥
5. 点击"保存"
6. 重启应用（如果需要）

**或者直接编辑配置文件：**
```bash
# 备份当前配置
cp data/config.json data/config.json.backup

# 编辑配置（需要了解加密格式）
# 建议使用应用内配置而不是手动编辑
```

## 故障排查

### Q17: 搜索功能不工作，如何排查？

**排查步骤：**

1. **检查MCP服务器状态**
   ```bash
   curl http://localhost:8000/api/config/mcp/tools
   ```

2. **检查后端日志**
   ```bash
   tail -f logs/backend.log
   ```

3. **测试MCP服务器**
   - 尝试手动启动MCP命令
   - 检查是否有错误信息

4. **检查网络连接**
   - 确保可以访问外部服务
   - 检查防火墙设置

5. **尝试使用默认配置**
   - 禁用所有自定义MCP服务器
   - 只使用SearXNG Simple MCP

### Q18: 如何重置MCP配置？

**方法1：通过应用**
1. 进入设置页面
2. 删除所有MCP服务器配置
3. 重新添加需要的配置

**方法2：删除配置文件**
```bash
# 备份当前配置
cp data/config.json data/config.json.backup

# 删除配置文件
rm data/config.json

# 重启应用，会创建新的配置文件
```

**方法3：手动编辑**
```bash
# 编辑 data/config.json
# 删除 mcpServers 部分
# 重启应用
```

## 更多帮助

### 相关文档

- [配置指南](CONFIGURATION.md) - 详细的MCP配置说明
- [快速入门](QUICKSTART.md) - 快速配置MCP
- [部署指南](DEPLOYMENT.md) - 生产环境MCP配置
- [API文档](API_DOCUMENTATION.md) - MCP相关API

### 获取支持

- 📖 查看文档
- 💬 在[Discussions](https://github.com/your-repo/discussions)提问
- 🐛 在[Issues](https://github.com/your-repo/issues)报告问题

---

**最后更新**: 2025-11-21
