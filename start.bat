@echo off
chcp 65001 >nul
title 健康报告工具

echo ==========================================
echo   启动健康报告生成工具
echo ==========================================
echo.

:: 启动后端 (FastAPI)
echo [1/2] 启动后端服务 (http://localhost:8000) ...
start "HealthReport-Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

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
