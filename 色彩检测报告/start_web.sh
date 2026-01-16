#!/bin/bash

echo "=================================="
echo "品牌色彩检测智能体 - 启动脚本"
echo "=================================="
echo ""

# 检查是否在虚拟环境中
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  建议在虚拟环境中运行"
    echo ""
    echo "创建虚拟环境："
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo ""
    read -p "是否继续？(y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 检查依赖
echo "📦 检查依赖..."

if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "❌ Streamlit 未安装"
    echo ""
    echo "正在安装必要的依赖..."
    pip3 install streamlit pillow numpy scikit-learn

    if [ $? -ne 0 ]; then
        echo "❌ 依赖安装失败"
        exit 1
    fi
fi

echo "✅ 依赖检查完成"
echo ""

# 启动 Web 应用
echo "🚀 启动 Web 应用..."
echo ""
echo "浏览器将自动打开 http://localhost:8501"
echo "按 Ctrl+C 停止服务器"
echo ""

streamlit run app.py
