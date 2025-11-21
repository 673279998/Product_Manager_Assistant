@echo off
REM Food Product Manager Assistant - Windows Stop Script

chcp 65001 >nul 2>&1

echo ==========================================
echo 食品产品经理助手 - 停止脚本
echo ==========================================
echo.

echo 停止后端服务...

REM 查找并终止占用8000端口的进程
netstat -ano | findstr :8000 | findstr LISTENING >nul 2>&1
if not errorlevel 1 (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
        echo 终止进程 PID: %%a
        taskkill /F /PID %%a >nul 2>&1
    )
    echo [成功] 后端服务已停止
) else (
    echo [提示] 未找到运行中的后端服务
)

echo.
echo 停止前端服务...

REM 查找并终止占用5173端口的进程
netstat -ano | findstr :5173 | findstr LISTENING >nul 2>&1
if not errorlevel 1 (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173 ^| findstr LISTENING') do (
        echo 终止进程 PID: %%a
        taskkill /F /PID %%a >nul 2>&1
    )
    echo [成功] 前端服务已停止
) else (
    echo [提示] 未找到运行中的前端服务
)

echo.
echo 清理残留进程...

REM 清理可能的uvicorn进程
tasklist | findstr /i "uvicorn" >nul 2>&1
if not errorlevel 1 (
    taskkill /F /IM python.exe /FI "WINDOWTITLE eq 食品产品经理助手 - 后端*" >nul 2>&1
    echo [成功] 清理uvicorn进程
)

REM 清理可能的node进程（vite）
tasklist | findstr /i "node.exe" >nul 2>&1
if not errorlevel 1 (
    taskkill /F /IM node.exe /FI "WINDOWTITLE eq 食品产品经理助手 - 前端*" >nul 2>&1
    echo [成功] 清理node进程
)

echo.
echo ==========================================
echo 所有服务已停止
echo ==========================================
echo.
pause
