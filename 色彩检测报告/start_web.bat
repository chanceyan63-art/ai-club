@echo off
echo ==================================
echo 品牌色彩检测智能体 - 启动脚本
echo ==================================
echo.

echo 📦 检查依赖...
python -c "import streamlit" 2>nul
if %errorlevel% neq 0 (
    echo ❌ Streamlit 未安装
    echo.
    echo 正在安装必要的依赖...
    pip install streamlit pillow numpy scikit-learn
)

echo ✅ 依赖检查完成
echo.

echo 🚀 启动 Web 应用...
echo.
echo 浏览器将自动打开 http://localhost:8501
echo 按 Ctrl+C 停止服务器
echo.

streamlit run app.py
pause
