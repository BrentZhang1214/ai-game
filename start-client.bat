@echo off
REM Reflection Maze AI Client 启动脚本
REM 在 Windows 下运行 AI Agent 客户端演示

echo ============================================================
echo Reflection Maze AI Client Demo
echo ============================================================
echo.

REM 切换到项目目录
cd /d F:\Linux\hermes\projects\ai-game

REM 检查虚拟环境是否存在
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 虚拟环境不存在
    echo 请先在 WSL 中运行: python3 -m venv venv
    pause
    exit /b 1
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 运行客户端演示
echo 启动 AI Agent 客户端演示...
echo 确保服务器已启动（start-server.bat）
echo.
python ai_client.py

pause