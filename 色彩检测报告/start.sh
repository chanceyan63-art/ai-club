#!/bin/bash
# 品牌色彩检测智能体 - 启动脚本

echo "======================================"
echo "  品牌色彩检测智能体"
echo "======================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 Python 3"
    echo "请先安装 Python 3.9 或更高版本"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3 -m venv venv
    echo "虚拟环境创建完成"
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 检查依赖
if ! python -c "import streamlit" 2>/dev/null; then
    echo "安装依赖库（首次运行需要几分钟）..."
    pip install -r requirements.txt
    echo "依赖安装完成"
fi

# 启动应用
echo ""
echo "启动应用..."
echo "访问地址: http://localhost:8501"
echo "按 Ctrl+C 停止"
echo ""

streamlit run app.py
