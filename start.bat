@echo off
REM Food Product Manager Assistant - Windows Startup Script

chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

REM 禁用Conda自动激活，确保使用venv环境
set CONDA_AUTO_ACTIVATE_BASE=false
set PYTHONNOUSERSITE=1

echo ==========================================
echo 食品产品经理助手 - 启动脚本
echo ==========================================
echo.

REM Check Python version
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

REM Check Node.js version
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

REM Create virtual environment if not exists
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
    echo [成功] 虚拟环境已创建
)

REM Deactivate any conda environment first
if defined CONDA_DEFAULT_ENV (
    echo 检测到Conda环境，正在切换到venv...
    call conda deactivate 2>nul
)

REM Activate virtual environment
echo 激活虚拟环境...
call venv\Scripts\activate.bat

REM Verify we're using the correct Python
echo 验证Python环境...
where python
python -c "import sys; print(f'Python路径: {sys.executable}')"

REM Install dependencies
echo 安装Python依赖...
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo [成功] Python依赖已安装

REM Initialize database
if not exist "..\data\database.db" (
    echo 初始化数据库...
    if not exist "..\data" mkdir ..\data
    python -c "from app.models.database import init_db; init_db()"
    echo [成功] 数据库已初始化
)

REM Run database migration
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

REM Install dependencies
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

REM Create logs directory
if not exist "logs" mkdir logs

REM Check if port 8000 is in use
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

REM Deactivate conda if active
if defined CONDA_DEFAULT_ENV (
    call conda deactivate 2>nul
)

call venv\Scripts\activate.bat

echo 后端服务启动中...
echo 后端API: http://localhost:8000
echo API文档: http://localhost:8000/docs

REM Start backend in new window (minimized, logs to file)
REM Use full path to venv python to avoid conda interference
start "食品产品经理助手 - 后端" /min cmd /c "call venv\Scripts\activate.bat && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > ..\logs\backend.log 2>&1"

REM Wait for backend to start
echo 等待后端服务启动...
timeout /t 10 >nul

REM Enhanced backend startup check with retries
set backend_startup_check=0
:check_backend_loop
netstat -ano | findstr :8000 | findstr LISTENING >nul 2>&1
if not errorlevel 1 (
    echo [成功] 后端服务已启动
    goto backend_startup_ok
)

set /a backend_startup_check+=1
if %backend_startup_check% gtr 6 (
    goto backend_startup_failed
)

echo 等待服务启动中... (%backend_startup_check%/6)
timeout /t 3 >nul
goto check_backend_loop

:backend_startup_ok

echo [成功] 后端服务已启动
goto frontend_start

:backend_startup_failed
echo [错误] 后端服务启动失败
echo 请查看日志: logs\backend.log
pause
exit /b 1

:frontend_start
cd ..

echo.
echo ==========================================
echo 启动前端服务...
echo ==========================================

REM Check if port 5173 is in use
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

REM Start frontend in new window
start "食品产品经理助手 - 前端" /min cmd /c "npm run dev > ..\logs\frontend.log 2>&1"

REM Wait for frontend to start
timeout /t 8 >nul

REM Check if frontend started successfully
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
echo 正在打开浏览器...
timeout /t 2 >nul

REM Open browser
start http://localhost:5173

echo.
echo ==========================================
echo 重要提示
echo ==========================================
echo.
echo 应用正在后台运行中...
echo.
echo 前后端服务已在独立窗口中启动
echo 您可以安全地关闭此窗口
echo.
echo 停止应用请运行: stop.bat
echo.
echo ==========================================
echo.
echo 按任意键关闭此窗口（不影响应用运行）...
pause >nul
