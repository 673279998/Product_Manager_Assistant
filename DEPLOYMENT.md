# 部署指南

本文档提供食品产品经理助手的详细部署说明。

## 目录

- [系统要求](#系统要求)
- [本地开发部署](#本地开发部署)
- [生产环境部署](#生产环境部署)
- [Docker部署](#docker部署)
- [性能优化](#性能优化)
- [故障排查](#故障排查)

## 系统要求

### 最低配置

- **操作系统**: Windows 10+, macOS 10.15+, Linux (Ubuntu 20.04+)
- **CPU**: 双核处理器
- **内存**: 4GB RAM
- **存储**: 2GB可用空间
- **Python**: 3.10或更高版本
- **Node.js**: 18或更高版本

### 推荐配置

- **CPU**: 四核或更高
- **内存**: 8GB RAM或更高
- **存储**: 10GB可用空间（用于数据和导出文件）
- **网络**: 稳定的互联网连接（用于LLM和搜索API调用）

### 可选依赖

- **uv/uvx**: Python包管理器，用于运行Python MCP服务器
  - 安装: `pip install uv` 或访问 https://docs.astral.sh/uv/
- **npx**: Node.js包运行器，用于运行Node.js MCP服务器
  - 随Node.js自动安装

## 本地开发部署

### 1. 克隆项目

```bash
git clone <repository-url>
cd food-product-manager-assistant
```

### 2. 后端设置

#### Windows

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python -c "from app.models.database import init_db; init_db()"

# 运行数据库迁移（添加索引）
python migrate_add_indexes.py

# 启动开发服务器
uvicorn app.main:app --reload --port 8000
```

#### Linux/macOS

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python -c "from app.models.database import init_db; init_db()"

# 运行数据库迁移
python migrate_add_indexes.py

# 启动开发服务器
uvicorn app.main:app --reload --port 8000
```

### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 4. 访问应用

- 前端: http://localhost:5173
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 生产环境部署

### 1. 构建前端

```bash
cd frontend

# 安装依赖
npm install

# 构建生产版本
npm run build

# 构建产物在 dist/ 目录
```

### 2. 配置后端服务前端静态文件

编辑 `backend/app/main.py`，确保包含静态文件服务配置：

```python
from fastapi.staticfiles import StaticFiles

# 服务前端静态文件
app.mount("/", StaticFiles(directory="../frontend/dist", html=True), name="static")
```

### 3. 使用生产服务器运行

#### 使用 Gunicorn (Linux/macOS)

```bash
cd backend

# 安装gunicorn
pip install gunicorn

# 启动服务（4个worker进程）
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log
```

#### 使用 Uvicorn (跨平台)

```bash
cd backend

# 生产模式启动
uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --no-access-log
```

### 4. 配置反向代理 (可选)

#### Nginx配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # API请求
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 增加超时时间（用于LLM长时间请求）
        proxy_read_timeout 120s;
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
    }

    # 文件上传大小限制
    client_max_body_size 100M;
}
```

### 5. 配置系统服务 (Linux)

创建 systemd 服务文件 `/etc/systemd/system/food-pm-assistant.service`:

```ini
[Unit]
Description=Food Product Manager Assistant
After=network.target

[Service]
Type=notify
User=your-user
Group=your-group
WorkingDirectory=/path/to/food-product-manager-assistant/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable food-pm-assistant
sudo systemctl start food-pm-assistant
sudo systemctl status food-pm-assistant
```

## Docker部署

### 1. 创建Dockerfile

**后端Dockerfile** (`backend/Dockerfile`):

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建数据目录
RUN mkdir -p /app/data

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**前端Dockerfile** (`frontend/Dockerfile`):

```dockerfile
FROM node:18-alpine as builder

WORKDIR /app

# 复制依赖文件
COPY package*.json ./

# 安装依赖
RUN npm ci

# 复制源代码
COPY . .

# 构建
RUN npm run build

# 生产镜像
FROM nginx:alpine

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制nginx配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

### 2. 创建docker-compose.yml

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./backend/app:/app/app
    environment:
      - ENVIRONMENT=production
      - DATABASE_URL=sqlite:///./data/database.db
    restart: unless-stopped

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  data:
```

### 3. 启动Docker容器

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 性能优化

### 1. 数据库优化

```bash
# 运行索引迁移脚本
cd backend
python migrate_add_indexes.py
```

确保以下索引已创建：
- projects表: name, status, created_at
- analyses表: project_id, type, created_at
- history表: action_type, created_at
- favorites表: folder_id, item_type

### 2. 前端优化

- 启用代码分割和懒加载
- 配置React Query缓存策略
- 使用虚拟滚动处理长列表
- 启用Gzip压缩

### 3. 后端优化

```python
# 在 main.py 中配置
from fastapi.middleware.gzip import GZipMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

### 4. 缓存配置

配置React Query缓存时间：

```typescript
// frontend/src/lib/queryClient.ts
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5分钟
      cacheTime: 10 * 60 * 1000, // 10分钟
    },
  },
});
```

## 安全配置

### 1. API密钥安全

- 使用应用内加密配置存储API密钥
- 不要在环境变量中存储敏感信息
- 定期轮换API密钥

### 2. 文件权限

```bash
# 设置数据目录权限
chmod 700 data/
chmod 600 data/config.json
chmod 644 data/database.db
```

### 3. HTTPS配置 (生产环境)

使用Let's Encrypt配置免费SSL证书：

```bash
# 安装certbot
sudo apt-get install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo certbot renew --dry-run
```

## 备份策略

### 1. 数据库备份

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# 备份数据库
cp data/database.db "$BACKUP_DIR/database_$DATE.db"

# 备份配置文件
cp data/config.json "$BACKUP_DIR/config_$DATE.json"

# 删除30天前的备份
find "$BACKUP_DIR" -name "database_*.db" -mtime +30 -delete
find "$BACKUP_DIR" -name "config_*.json" -mtime +30 -delete
```

### 2. 定时备份 (Linux)

```bash
# 添加到crontab
crontab -e

# 每天凌晨2点备份
0 2 * * * /path/to/backup.sh
```

## 监控和日志

### 1. 日志配置

```python
# backend/app/core/config.py
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

### 2. 健康检查端点

```python
# backend/app/main.py
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }
```

## 故障排查

### 常见问题

#### 1. 后端无法启动

**问题**: `ModuleNotFoundError: No module named 'xxx'`

**解决**:
```bash
# 确保虚拟环境已激活
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# 重新安装依赖
pip install -r requirements.txt
```

#### 2. 前端无法连接后端

**问题**: CORS错误或连接被拒绝

**解决**:
- 检查后端是否运行在8000端口
- 检查 `vite.config.ts` 中的代理配置
- 检查后端CORS配置

#### 3. MCP服务器无法启动

**问题**: `Command 'uvx' not found`

**解决**:
```bash
# 安装uv
pip install uv

# 或使用npx（需要Node.js）
npm install -g npx
```

#### 4. 数据库锁定错误

**问题**: `database is locked`

**解决**:
- 确保只有一个后端实例在运行
- 检查是否有其他进程占用数据库文件
- 重启应用

#### 5. LLM API调用失败

**问题**: API密钥无效或超时

**解决**:
- 在设置页面验证API密钥
- 检查网络连接
- 检查API提供商服务状态
- 增加超时时间配置

#### 6. Windows下中文显示乱码

**问题**: 双击start.bat后中文显示为乱码

**原因**: Windows CMD默认使用GBK编码，而脚本使用UTF-8编码

**解决方法**:

**方法1：使用最新版本的start.bat（推荐）**
- 最新版本已自动设置UTF-8编码
- 重新下载或更新start.bat文件

**方法2：使用PowerShell运行**
```powershell
# 在PowerShell中运行
.\start.bat
```

**方法3：手动设置CMD编码**
```bash
# 在运行start.bat之前执行
chcp 65001

# 然后运行
start.bat
```

**方法4：修改CMD默认编码**
1. 打开注册表编辑器（regedit）
2. 导航到：`HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Command Processor`
3. 新建字符串值：`Autorun`
4. 设置值为：`chcp 65001`
5. 重启CMD

**方法5：使用Windows Terminal（推荐）**
- 下载并安装Windows Terminal
- 自动支持UTF-8编码
- 更好的显示效果

### 日志查看

```bash
# 查看后端日志
tail -f backend/logs/app.log

# 查看系统服务日志
sudo journalctl -u food-pm-assistant -f

# 查看Docker日志
docker-compose logs -f backend
```

## 升级指南

### 1. 备份数据

```bash
# 备份数据库和配置
cp data/database.db data/database.db.backup
cp data/config.json data/config.json.backup
```

### 2. 更新代码

```bash
git pull origin main
```

### 3. 更新依赖

```bash
# 后端
cd backend
pip install -r requirements.txt --upgrade

# 前端
cd frontend
npm install
```

### 4. 运行迁移

```bash
cd backend
python migrate_add_indexes.py
```

### 5. 重启服务

```bash
# 开发环境
# 重启后端和前端服务

# 生产环境
sudo systemctl restart food-pm-assistant

# Docker
docker-compose restart
```

## 性能基准

### 预期性能指标

- API响应时间: < 100ms (不含LLM调用)
- LLM分析时间: 10-60秒 (取决于提供商和查询复杂度)
- 搜索查询时间: 2-10秒
- 数据库查询: < 50ms
- 前端首屏加载: < 2秒

### 性能测试

```bash
# 使用Apache Bench测试API性能
ab -n 1000 -c 10 http://localhost:8000/api/projects

# 使用Lighthouse测试前端性能
npm install -g lighthouse
lighthouse http://localhost:5173
```

## 扩展性考虑

### 水平扩展

如需处理更高负载：

1. 使用负载均衡器（如Nginx）分发请求
2. 运行多个后端实例
3. 使用PostgreSQL替代SQLite
4. 实现Redis缓存层

### 垂直扩展

- 增加服务器CPU和内存
- 优化数据库查询
- 启用更多worker进程

## 支持

如遇到部署问题，请：

1. 查看日志文件
2. 检查系统要求是否满足
3. 参考故障排查章节
4. 提交Issue到项目仓库

---

**最后更新**: 2025-11-21
