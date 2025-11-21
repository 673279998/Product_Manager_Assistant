#!/bin/bash

# 食品产品经理助手 - Linux/macOS 启动脚本

set -e

echo "=========================================="
echo "食品产品经理助手 - 启动脚本"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查Python版本
check_python() {
    echo "检查Python版本..."
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)
        
        if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
            echo -e "${GREEN}✓ Python $PYTHON_VERSION${NC}"
            PYTHON_CMD=python3
        else
            echo -e "${RED}✗ Python版本过低，需要3.10或更高版本${NC}"
            exit 1
        fi
    else
        echo -e "${RED}✗ 未找到Python3${NC}"
        exit 1
    fi
}

# 检查Node.js版本
check_node() {
    echo "检查Node.js版本..."
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version | cut -d'v' -f2)
        NODE_MAJOR=$(echo $NODE_VERSION | cut -d'.' -f1)
        
        if [ "$NODE_MAJOR" -ge 18 ]; then
            echo -e "${GREEN}✓ Node.js $NODE_VERSION${NC}"
        else
            echo -e "${RED}✗ Node.js版本过低，需要18或更高版本${NC}"
            exit 1
        fi
    else
        echo -e "${RED}✗ 未找到Node.js${NC}"
        exit 1
    fi
}

# 初始化后端
init_backend() {
    echo ""
    echo "=========================================="
    echo "初始化后端..."
    echo "=========================================="
    
    cd backend
    
    # 创建虚拟环境（如果不存在）
    if [ ! -d "venv" ]; then
        echo "创建Python虚拟环境..."
        $PYTHON_CMD -m venv venv
        echo -e "${GREEN}✓ 虚拟环境已创建${NC}"
    fi
    
    # 激活虚拟环境
    echo "激活虚拟环境..."
    source venv/bin/activate
    
    # 安装依赖
    echo "安装Python依赖..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
    echo -e "${GREEN}✓ Python依赖已安装${NC}"
    
    # 初始化数据库
    if [ ! -f "../data/database.db" ]; then
        echo "初始化数据库..."
        mkdir -p ../data
        $PYTHON_CMD -c "from app.models.database import init_db; init_db()"
        echo -e "${GREEN}✓ 数据库已初始化${NC}"
    fi
    
    # 运行数据库迁移
    if [ -f "migrate_add_indexes.py" ]; then
        echo "运行数据库迁移..."
        $PYTHON_CMD migrate_add_indexes.py
        echo -e "${GREEN}✓ 数据库迁移完成${NC}"
    fi
    
    cd ..
}

# 初始化前端
init_frontend() {
    echo ""
    echo "=========================================="
    echo "初始化前端..."
    echo "=========================================="
    
    cd frontend
    
    # 安装依赖
    if [ ! -d "node_modules" ]; then
        echo "安装Node.js依赖..."
        npm install
        echo -e "${GREEN}✓ Node.js依赖已安装${NC}"
    else
        echo -e "${GREEN}✓ Node.js依赖已存在${NC}"
    fi
    
    cd ..
}

# 启动后端服务
start_backend() {
    echo ""
    echo "=========================================="
    echo "启动后端服务..."
    echo "=========================================="
    
    cd backend
    source venv/bin/activate
    
    # 检查端口是否被占用
    if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}⚠ 端口8000已被占用${NC}"
        echo "是否要终止占用进程？(y/n)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            lsof -ti:8000 | xargs kill -9
            echo -e "${GREEN}✓ 已终止占用进程${NC}"
        else
            echo -e "${RED}✗ 无法启动后端服务${NC}"
            exit 1
        fi
    fi
    
    echo "后端服务启动中..."
    echo -e "${GREEN}后端API: http://localhost:8000${NC}"
    echo -e "${GREEN}API文档: http://localhost:8000/docs${NC}"
    
    # 在后台启动后端
    nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > ../backend.pid
    
    # 等待后端启动
    sleep 3
    
    if ps -p $BACKEND_PID > /dev/null; then
        echo -e "${GREEN}✓ 后端服务已启动 (PID: $BACKEND_PID)${NC}"
    else
        echo -e "${RED}✗ 后端服务启动失败${NC}"
        cat ../logs/backend.log
        exit 1
    fi
    
    cd ..
}

# 启动前端服务
start_frontend() {
    echo ""
    echo "=========================================="
    echo "启动前端服务..."
    echo "=========================================="
    
    cd frontend
    
    # 检查端口是否被占用
    if lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}⚠ 端口5173已被占用${NC}"
        echo "是否要终止占用进程？(y/n)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            lsof -ti:5173 | xargs kill -9
            echo -e "${GREEN}✓ 已终止占用进程${NC}"
        else
            echo -e "${RED}✗ 无法启动前端服务${NC}"
            exit 1
        fi
    fi
    
    echo "前端服务启动中..."
    echo -e "${GREEN}前端应用: http://localhost:5173${NC}"
    
    # 在后台启动前端
    nohup npm run dev > ../logs/frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > ../frontend.pid
    
    # 等待前端启动
    sleep 5
    
    if ps -p $FRONTEND_PID > /dev/null; then
        echo -e "${GREEN}✓ 前端服务已启动 (PID: $FRONTEND_PID)${NC}"
    else
        echo -e "${RED}✗ 前端服务启动失败${NC}"
        cat ../logs/frontend.log
        exit 1
    fi
    
    cd ..
}

# 显示启动信息
show_info() {
    echo ""
    echo "=========================================="
    echo "应用已成功启动！"
    echo "=========================================="
    echo ""
    echo -e "${GREEN}前端应用: http://localhost:5173${NC}"
    echo -e "${GREEN}后端API: http://localhost:8000${NC}"
    echo -e "${GREEN}API文档: http://localhost:8000/docs${NC}"
    echo ""
    echo "日志文件:"
    echo "  - 后端: logs/backend.log"
    echo "  - 前端: logs/frontend.log"
    echo ""
    echo "停止应用:"
    echo "  ./stop.sh"
    echo ""
    echo "查看日志:"
    echo "  tail -f logs/backend.log"
    echo "  tail -f logs/frontend.log"
    echo ""
}

# 主函数
main() {
    # 创建日志目录
    mkdir -p logs
    
    # 检查系统要求
    check_python
    check_node
    
    # 初始化
    init_backend
    init_frontend
    
    # 启动服务
    start_backend
    start_frontend
    
    # 显示信息
    show_info
}

# 运行主函数
main
