@echo off
REM 品牌色彩检测智能体 - 启动脚本 (Windows)

echo ======================================
echo   品牌色彩检测智能体
echo ======================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python
    echo 请先安装 Python 3.9 或更高版本
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv\" (
    echo 创建 Python 虚拟环境...
    python -m venv venv
    echo 虚拟环境创建完成
)

REM 激活虚拟环境
echo 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查依赖
python -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo 安装依赖库（首次运行需要几分钟）...
    pip install -r requirements.txt
    echo 依赖安装完成
)

REM 启动应用
echo.
echo 启动应用...
echo 访问地址: http://localhost:8501
echo 按 Ctrl+C 停止
echo.

streamlit run app.py

pause
