@echo off
chcp 65001 >nul
title 健康报告工具

echo ==========================================
echo   启动健康报告生成工具
echo ==========================================
echo.

:: ─── 清理占用 8000 端口的残留进程 ───
echo [0] 检查 8000 端口占用情况...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000 ^| findstr LISTENING') do (
    echo [0] 发现残留进程 PID=%%a，正在终止...
    taskkill /F /PID %%a >nul 2>&1
)
timeout /t 1 >nul

:: 启动后端 (FastAPI)
echo [1/2] 启动后端服务 (http://localhost:8000) ...
start "HealthReport-Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 127.0.0.1 --port 8005 --reload"

:: 启动前端 (Vite)
echo [2/2] 启动前端服务 (http://localhost:5173) ...
start "HealthReport-Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ==========================================
echo   服务已启动
echo   Backend:  http://localhost:8000
echo   Frontend: http://localhost:5173
echo ==========================================
echo.
echo 关闭此窗口不会停止服务
pause