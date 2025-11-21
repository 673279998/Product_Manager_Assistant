#!/bin/bash

# 食品产品经理助手 - Linux/macOS 停止脚本

set -e

echo "=========================================="
echo "食品产品经理助手 - 停止脚本"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 停止后端服务
stop_backend() {
    echo "停止后端服务..."
    
    if [ -f "backend.pid" ]; then
        BACKEND_PID=$(cat backend.pid)
        
        if ps -p $BACKEND_PID > /dev/null 2>&1; then
            kill $BACKEND_PID
            echo -e "${GREEN}✓ 后端服务已停止 (PID: $BACKEND_PID)${NC}"
        else
            echo -e "${YELLOW}⚠ 后端服务未运行${NC}"
        fi
        
        rm backend.pid
    else
        # 尝试通过端口查找进程
        if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo "通过端口查找后端进程..."
            lsof -ti:8000 | xargs kill -9
            echo -e "${GREEN}✓ 后端服务已停止${NC}"
        else
            echo -e "${YELLOW}⚠ 未找到运行中的后端服务${NC}"
        fi
    fi
}

# 停止前端服务
stop_frontend() {
    echo "停止前端服务..."
    
    if [ -f "frontend.pid" ]; then
        FRONTEND_PID=$(cat frontend.pid)
        
        if ps -p $FRONTEND_PID > /dev/null 2>&1; then
            kill $FRONTEND_PID
            echo -e "${GREEN}✓ 前端服务已停止 (PID: $FRONTEND_PID)${NC}"
        else
            echo -e "${YELLOW}⚠ 前端服务未运行${NC}"
        fi
        
        rm frontend.pid
    else
        # 尝试通过端口查找进程
        if lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo "通过端口查找前端进程..."
            lsof -ti:5173 | xargs kill -9
            echo -e "${GREEN}✓ 前端服务已停止${NC}"
        else
            echo -e "${YELLOW}⚠ 未找到运行中的前端服务${NC}"
        fi
    fi
}

# 清理进程
cleanup() {
    echo ""
    echo "清理残留进程..."
    
    # 清理可能的uvicorn进程
    pkill -f "uvicorn app.main:app" 2>/dev/null && echo -e "${GREEN}✓ 清理uvicorn进程${NC}" || true
    
    # 清理可能的vite进程
    pkill -f "vite" 2>/dev/null && echo -e "${GREEN}✓ 清理vite进程${NC}" || true
}

# 主函数
main() {
    stop_backend
    stop_frontend
    cleanup
    
    echo ""
    echo "=========================================="
    echo "所有服务已停止"
    echo "=========================================="
    echo ""
}

# 运行主函数
main
