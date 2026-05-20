@echo off
chcp 65001 >nul
echo ============================================================
echo 爱马仕玩游戏 - 真正的 AI Agent 决策过程
echo ============================================================
echo.

F:
cd \Linux\hermes\projects\ai-game

if not exist "venv\Scripts\activate.bat" (
    echo [错误] 虚拟环境不存在
    echo 请先在 WSL 中运行以下命令：
    echo   python3 -m venv venv
    echo   source venv/bin/activate
    echo   pip install flask flask-cors requests
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

echo 启动爱马仕玩游戏...
echo 你将看到我的完整思考、决策、学习过程
echo.
python hermes-plays.py

echo.
echo ============================================================
echo 游戏结束
echo ============================================================
pause
