@echo off
REM Reflection Maze API Server 启动脚本
REM 在 Windows 下启动 HTTP API 服务器

echo ============================================================
echo Reflection Maze API Server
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

REM 启动服务器
echo 启动服务器...
echo API 地址: http://localhost:5000
echo.
python api_server.py

pause