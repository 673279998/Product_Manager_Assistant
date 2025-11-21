# 配置指南

本文档详细说明食品产品经理助手的所有配置选项。

## 目录

- [配置文件位置](#配置文件位置)
- [LLM提供商配置](#llm提供商配置)
- [搜索服务配置](#搜索服务配置)
- [MCP服务器配置](#mcp服务器配置)
- [应用配置](#应用配置)
- [高级配置](#高级配置)

## 配置文件位置

### 主配置文件

- **位置**: `data/config.json`
- **格式**: JSON（加密存储）
- **创建**: 首次运行时自动创建
- **备份**: 建议定期备份此文件

### 环境变量配置

- **位置**: `.env`（从`.env.example`复制）
- **用途**: 开发环境配置
- **优先级**: 低于应用内配置

## LLM提供商配置

### 配置方式

#### 方式一：应用内配置（推荐）

1. 启动应用
2. 进入"设置"页面
3. 点击"添加LLM提供商"
4. 填写配置信息
5. 点击"验证连接"测试
6. 保存配置

#### 方式二：直接编辑配置文件

编辑 `data/config.json`:

```json
{
  "llm_providers": {
    "provider_name": {
      "api_key": "encrypted_key",
      "base_url": "https://api.example.com/v1",
      "model": "model-name",
      "api_type": "openai",
      "enabled": true
    }
  },
  "default_provider": "provider_name"
}
```

### OpenAI官方配置

```json
{
  "llm_providers": {
    "openai": {
      "api_key": "sk-...",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4-turbo-preview",
      "api_type": "openai",
      "enabled": true
    }
  }
}
```

**可用模型:**
- `gpt-4-turbo-preview` - 最新GPT-4 Turbo
- `gpt-4` - GPT-4标准版
- `gpt-3.5-turbo` - 更快更便宜的选择

### Anthropic官方配置

```json
{
  "llm_providers": {
    "anthropic": {
      "api_key": "sk-ant-...",
      "base_url": "https://api.anthropic.com",
      "model": "claude-3-opus-20240229",
      "api_type": "anthropic",
      "enabled": true
    }
  }
}
```

**可用模型:**
- `claude-3-opus-20240229` - 最强大的Claude 3
- `claude-3-sonnet-20240229` - 平衡性能和成本
- `claude-3-haiku-20240307` - 最快最便宜

### 兼容OpenAI格式的第三方服务

许多第三方服务提供OpenAI兼容的API：

#### DeepSeek

```json
{
  "llm_providers": {
    "deepseek": {
      "api_key": "sk-...",
      "base_url": "https://api.deepseek.com/v1",
      "model": "deepseek-chat",
      "api_type": "openai",
      "enabled": true
    }
  }
}
```

#### 智谱AI (GLM)

```json
{
  "llm_providers": {
    "zhipu": {
      "api_key": "...",
      "base_url": "https://open.bigmodel.cn/api/paas/v4",
      "model": "glm-4",
      "api_type": "openai",
      "enabled": true
    }
  }
}
```

#### 本地Ollama

```json
{
  "llm_providers": {
    "ollama": {
      "api_key": "not-needed",
      "base_url": "http://localhost:11434/v1",
      "model": "llama2",
      "api_type": "openai",
      "enabled": true
    }
  }
}
```

### 多提供商配置

可以同时配置多个提供商：

```json
{
  "llm_providers": {
    "openai": {
      "api_key": "sk-...",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4-turbo-preview",
      "api_type": "openai",
      "enabled": true
    },
    "anthropic": {
      "api_key": "sk-ant-...",
      "base_url": "https://api.anthropic.com",
      "model": "claude-3-opus-20240229",
      "api_type": "anthropic",
      "enabled": true
    },
    "deepseek": {
      "api_key": "sk-...",
      "base_url": "https://api.deepseek.com/v1",
      "model": "deepseek-chat",
      "api_type": "openai",
      "enabled": true
    }
  },
  "default_provider": "openai"
}
```

在使用时可以选择不同的提供商。

## 搜索服务配置

### 传统搜索API

#### SerpAPI

```json
{
  "search_providers": {
    "serpapi": {
      "api_key": "your-serpapi-key",
      "enabled": true
    }
  }
}
```

获取API密钥: https://serpapi.com/

#### Tavily

```json
{
  "search_providers": {
    "tavily": {
      "api_key": "your-tavily-key",
      "enabled": true
    }
  }
}
```

获取API密钥: https://tavily.com/

### 默认搜索提供商

```json
{
  "default_search_provider": "mcp"
}
```

可选值:
- `"mcp"` - 使用MCP搜索工具（推荐）
- `"serpapi"` - 使用SerpAPI
- `"tavily"` - 使用Tavily

## MCP服务器配置

### 重要说明：MCP配置存储位置

**所有MCP配置（包括API密钥）都存储在后端，不在前端。**

#### 配置存储位置

- ✅ **后端**: `data/config.json`（加密存储）
- ❌ **前端**: 只负责UI展示，不存储敏感信息

#### 配置流程

1. 用户在前端设置页面填写MCP配置
2. 前端通过API (`POST /api/config/mcp`) 发送到后端
3. 后端使用Fernet加密API密钥
4. 加密后的配置存储在 `data/config.json`
5. 后端启动MCP服务器时读取并解密配置

#### 支持的MCP服务器范围

**应用支持任何符合MCP协议的服务器**，不限于特定服务：

**无需API密钥：**
- ✅ SearXNG Simple MCP（推荐，完全免费）
- ✅ 本地自定义MCP服务器

**需要API密钥：**
- ✅ Brave Search
- ✅ Exa Search
- ✅ Google Search
- ✅ Tavily MCP
- ✅ 任何第三方MCP服务器

#### 环境变量 vs 应用内配置

**推荐：应用内配置（通过设置页面）**
- ✅ 加密存储，更安全
- ✅ 图形界面，易于管理
- ✅ 支持多个配置
- ✅ 可以随时修改和测试

**可选：环境变量（.env文件）**
- ⚠️ 仅用于开发环境
- ⚠️ 优先级低于应用内配置
- ⚠️ 不加密，安全性较低

**关于.env.example中的API密钥：**

`.env.example`中列出的`BRAVE_API_KEY`、`EXA_API_KEY`等只是**常用示例**，并非完整列表。

- 这些示例仅供参考
- 您可以为任何MCP服务器添加环境变量
- 但**强烈建议使用应用内配置**而非环境变量

### 配置格式

```json
{
  "mcpServers": {
    "server-name": {
      "command": "uvx",
      "args": ["arg1", "arg2"],
      "env": {
        "ENV_VAR": "value"
      },
      "enabled": true
    }
  }
}
```

### 常用MCP搜索服务器

应用支持**任何**符合MCP协议的搜索服务器。以下是常用示例：

#### SearXNG Simple MCP（推荐，无需API密钥）

```json
{
  "mcpServers": {
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": [
        "--from",
        "iflow-mcp_searxng-simple-mcp",
        "searxng-simple-mcp"
      ],
      "enabled": true
    }
  }
}
```

**特点:**
- ✅ 无需API密钥
- ✅ 聚合多个搜索引擎
- ✅ 隐私友好
- ✅ 完全免费
- 需要安装 `uv`

#### Brave Search

```json
{
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-brave-search"],
      "env": {
        "BRAVE_API_KEY": "your-brave-api-key"
      },
      "enabled": true
    }
  }
}
```

**获取API密钥**: https://brave.com/search/api/

#### Exa Search

```json
{
  "mcpServers": {
    "exa-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-exa"],
      "env": {
        "EXA_API_KEY": "your-exa-api-key"
      },
      "enabled": true
    }
  }
}
```

**获取API密钥**: https://exa.ai/

#### Google Search

```json
{
  "mcpServers": {
    "google-search": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-google-search"],
      "env": {
        "GOOGLE_API_KEY": "your-google-api-key",
        "GOOGLE_CSE_ID": "your-custom-search-engine-id"
      },
      "enabled": true
    }
  }
}
```

**获取API密钥**: https://console.cloud.google.com/

#### Tavily MCP

```json
{
  "mcpServers": {
    "tavily-mcp": {
      "command": "npx",
      "args": ["-y", "@tavily/mcp-server"],
      "env": {
        "TAVILY_API_KEY": "your-tavily-api-key"
      },
      "enabled": true
    }
  }
}
```

**获取API密钥**: https://tavily.com/

#### 自定义MCP服务器

您可以添加任何符合MCP协议的服务器：

```json
{
  "mcpServers": {
    "custom-server": {
      "command": "uvx",  // 或 "npx" 或其他命令
      "args": ["your-mcp-package"],
      "env": {
        "CUSTOM_API_KEY": "your-api-key",
        "CUSTOM_CONFIG": "value"
      },
      "enabled": true
    }
  }
}
```

### 多MCP服务器配置

可以同时配置多个MCP服务器：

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
      "enabled": false
    }
  }
}
```

系统会自动选择启用的服务器。

## 应用配置

### 后端配置

编辑 `backend/app/core/config.py` 或使用环境变量：

```python
# 数据库配置
DATABASE_URL = "sqlite:///./data/database.db"

# 日志级别
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR

# CORS配置
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000"
]

# 超时配置
LLM_TIMEOUT = 90  # 秒
SEARCH_TIMEOUT = 30  # 秒

# 并发配置
MAX_CONCURRENT_REQUESTS = 5
```

### 前端配置

编辑 `frontend/vite.config.ts`:

```typescript
export default defineConfig({
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

## 高级配置

### 加密配置

API密钥自动使用Fernet加密存储。加密密钥基于机器特征自动生成。

**手动指定加密密钥（不推荐）:**

```python
# backend/app/core/encryption.py
ENCRYPTION_KEY = "your-base64-encoded-key"
```

### 数据库配置

#### 使用PostgreSQL（生产环境）

```python
# backend/app/core/config.py
DATABASE_URL = "postgresql://user:password@localhost/dbname"
```

需要安装额外依赖：
```bash
pip install psycopg2-binary
```

#### 数据库连接池

```python
# backend/app/models/database.py
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

### 缓存配置

#### React Query缓存

```typescript
// frontend/src/lib/queryClient.ts
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,      // 5分钟
      cacheTime: 10 * 60 * 1000,     // 10分钟
      retry: 3,                       // 重试次数
      retryDelay: 1000,              // 重试延迟
    },
  },
});
```

#### 后端缓存（可选）

使用Redis缓存LLM响应：

```python
# 需要安装: pip install redis
import redis

redis_client = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True
)
```

### 日志配置

#### 详细日志

```python
# backend/app/core/config.py
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.FileHandler('logs/error.log', level=logging.ERROR),
        logging.StreamHandler()
    ]
)
```

#### 日志轮转

```python
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'logs/app.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
```

### 性能调优

#### 数据库索引

```bash
# 运行索引迁移
cd backend
python migrate_add_indexes.py
```

#### Worker进程数

```bash
# 生产环境
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker
```

推荐worker数量: `(2 × CPU核心数) + 1`

#### 前端构建优化

```typescript
// vite.config.ts
export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          'react-vendor': ['react', 'react-dom'],
          'ui-vendor': ['@headlessui/react', 'lucide-react']
        }
      }
    },
    chunkSizeWarningLimit: 1000
  }
})
```

## 配置验证

### 验证LLM配置

```bash
# 使用应用内验证功能
# 或使用curl测试
curl -X POST http://localhost:8000/api/config/llm/validate \
  -H "Content-Type: application/json" \
  -d '{"provider_name": "openai"}'
```

### 验证MCP配置

```bash
# 查看可用的MCP工具
curl http://localhost:8000/api/config/mcp/tools
```

### 验证搜索配置

```bash
# 测试搜索功能
curl -X POST http://localhost:8000/api/analysis/market-trends \
  -H "Content-Type: application/json" \
  -d '{
    "query": "test query",
    "llm_provider": "openai"
  }'
```

## 配置最佳实践

### 1. 安全性

- ✅ 使用应用内加密配置存储API密钥
- ✅ 不要在代码中硬编码API密钥
- ✅ 不要将 `data/config.json` 提交到版本控制
- ✅ 定期轮换API密钥
- ✅ 使用环境变量仅用于开发环境

### 2. 性能

- ✅ 配置合适的缓存时间
- ✅ 使用数据库索引
- ✅ 根据硬件配置worker数量
- ✅ 启用Gzip压缩

### 3. 可靠性

- ✅ 配置多个LLM提供商作为备份
- ✅ 配置多个搜索服务
- ✅ 设置合理的超时时间
- ✅ 启用自动重试机制

### 4. 成本优化

- ✅ 使用缓存减少API调用
- ✅ 选择性价比高的模型
- ✅ 配置请求速率限制
- ✅ 监控API使用量

## 故障排查

### 配置文件损坏

```bash
# 备份当前配置
cp data/config.json data/config.json.backup

# 删除配置文件，重新初始化
rm data/config.json
# 重启应用，会自动创建新配置
```

### API密钥无效

1. 在设置页面重新输入API密钥
2. 点击"验证连接"测试
3. 检查API提供商账户状态
4. 检查API密钥权限

### MCP服务器无法启动

1. 检查 `uv` 或 `npx` 是否安装
2. 检查网络连接
3. 查看后端日志: `logs/app.log`
4. 尝试手动运行MCP命令测试

## 配置模板

### 完整配置示例

```json
{
  "llm_providers": {
    "openai": {
      "api_key": "encrypted_sk-...",
      "base_url": "https://api.openai.com/v1",
      "model": "gpt-4-turbo-preview",
      "api_type": "openai",
      "enabled": true
    },
    "anthropic": {
      "api_key": "encrypted_sk-ant-...",
      "base_url": "https://api.anthropic.com",
      "model": "claude-3-opus-20240229",
      "api_type": "anthropic",
      "enabled": true
    }
  },
  "default_provider": "openai",
  "search_providers": {
    "serpapi": {
      "api_key": "encrypted_...",
      "enabled": false
    },
    "tavily": {
      "api_key": "encrypted_...",
      "enabled": false
    }
  },
  "default_search_provider": "mcp",
  "mcpServers": {
    "searxng-simple-mcp": {
      "command": "uvx",
      "args": [
        "--from",
        "iflow-mcp_searxng-simple-mcp",
        "searxng-simple-mcp"
      ],
      "enabled": true
    }
  }
}
```

---

**最后更新**: 2025-11-21
