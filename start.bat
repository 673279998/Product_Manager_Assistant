@echo off
REM 食品产品经理助手 - Windows 启动脚本

setlocal enabledelayedexpansion

echo ==========================================
echo 食品产品经理助手 - 启动脚本
echo ==========================================
echo.

REM 检查Python版本
echo 检查Python版本...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python
    echo 请安装Python 3.10或更高版本
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [成功] Python %PYTHON_VERSION%

REM 检查Node.js版本
echo 检查Node.js版本...
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Node.js
    echo 请安装Node.js 18或更高版本
    pause
    exit /b 1
)

for /f "tokens=1" %%i in ('node --version') do set NODE_VERSION=%%i
echo [成功] Node.js %NODE_VERSION%

echo.
echo ==========================================
echo 初始化后端...
echo ==========================================

cd backend

REM 创建虚拟环境（如果不存在）
if not exist "venv" (
    echo 创建Python虚拟环境...
    python -m venv venv
    echo [成功] 虚拟环境已创建
)

REM 激活虚拟环境
echo 激活虚拟环境...
call venv\Scripts\activate.bat

REM 安装依赖
echo 安装Python依赖...
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo [成功] Python依赖已安装

REM 初始化数据库
if not exist "..\data\database.db" (
    echo 初始化数据库...
    if not exist "..\data" mkdir ..\data
    python -c "from app.models.database import init_db; init_db()"
    echo [成功] 数据库已初始化
)

REM 运行数据库迁移
if exist "migrate_add_indexes.py" (
    echo 运行数据库迁移...
    python migrate_add_indexes.py
    echo [成功] 数据库迁移完成
)

cd ..

echo.
echo ==========================================
echo 初始化前端...
echo ==========================================

cd frontend

REM 安装依赖
if not exist "node_modules" (
    echo 安装Node.js依赖...
    call npm install
    echo [成功] Node.js依赖已安装
) else (
    echo [成功] Node.js依赖已存在
)

cd ..

echo.
echo ==========================================
echo 启动后端服务...
echo ==========================================

REM 创建日志目录
if not exist "logs" mkdir logs

REM 检查端口8000是否被占用
netstat -ano | findstr :8000 | findstr LISTENING >nul 2>&1
if not errorlevel 1 (
    echo [警告] 端口8000已被占用
    echo 正在尝试终止占用进程...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
        taskkill /F /PID %%a >nul 2>&1
    )
    timeout /t 2 >nul
)

cd backend
call venv\Scripts\activate.bat

echo 后端服务启动中...
echo 后端API: http://localhost:8000
echo API文档: http://localhost:8000/docs

REM 启动后端（在新窗口）
start "食品产品经理助手 - 后端" /min cmd /c "uvicorn app.main:app --host 0.0.0.0 --port 8000 > ..\logs\backend.log 2>&1"

REM 等待后端启动
timeout /t 5 >nul

REM 检查后端是否启动成功
netstat -ano | findstr :8000 | findstr LISTENING >nul 2>&1
if errorlevel 1 (
    echo [错误] 后端服务启动失败
    echo 请查看日志: logs\backend.log
    pause
    exit /b 1
)

echo [成功] 后端服务已启动

cd ..

echo.
echo ==========================================
echo 启动前端服务...
echo ==========================================

REM 检查端口5173是否被占用
netstat -ano | findstr :5173 | findstr LISTENING >nul 2>&1
if not errorlevel 1 (
    echo [警告] 端口5173已被占用
    echo 正在尝试终止占用进程...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173 ^| findstr LISTENING') do (
        taskkill /F /PID %%a >nul 2>&1
    )
    timeout /t 2 >nul
)

cd frontend

echo 前端服务启动中...
echo 前端应用: http://localhost:5173

REM 启动前端（在新窗口）
start "食品产品经理助手 - 前端" /min cmd /c "npm run dev > ..\logs\frontend.log 2>&1"

REM 等待前端启动
timeout /t 8 >nul

REM 检查前端是否启动成功
netstat -ano | findstr :5173 | findstr LISTENING >nul 2>&1
if errorlevel 1 (
    echo [错误] 前端服务启动失败
    echo 请查看日志: logs\frontend.log
    pause
    exit /b 1
)

echo [成功] 前端服务已启动

cd ..

echo.
echo ==========================================
echo 应用已成功启动！
echo ==========================================
echo.
echo 前端应用: http://localhost:5173
echo 后端API: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.
echo 日志文件:
echo   - 后端: logs\backend.log
echo   - 前端: logs\frontend.log
echo.
echo 停止应用:
echo   stop.bat
echo.
echo 查看日志:
echo   type logs\backend.log
echo   type logs\frontend.log
echo.
echo 按任意键打开浏览器...
pause >nul

REM 打开浏览器
start http://localhost:5173

echo.
echo 应用正在运行中...
echo 关闭此窗口不会停止应用
echo 使用 stop.bat 停止应用
echo.
pause
