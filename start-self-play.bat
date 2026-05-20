@echo off
chcp 65001 >nul
echo ============================================================
echo Reflection Maze - 自我对弈模式
echo ============================================================
echo.

F:
cd \Linux\hermes\projects\ai-game

if not exist "venv\Scripts\activate.bat" (
    echo [错误] 虚拟环境不存在，请先在 WSL 中运行：
    echo   python3 -m venv venv
    echo   source venv/bin/activate
    echo   pip install flask flask-cors requests
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

echo 启动自我对弈...
echo 你将看到 AI Agent 的思考过程和决策
echo.
python self-play.py

pause
