#!/bin/bash
# AI前沿日报 - 启动脚本

echo "=========================================="
echo "AI前沿日报系统"
echo "=========================================="

# 进入项目目录
cd "$(dirname "$0")"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    echo "安装依赖..."
    pip install flask flask-cors apscheduler
else
    source venv/bin/activate
fi

# 启动服务
echo ""
echo "启动方式:"
echo "  1. API服务 (访问 http://localhost:5000)"
echo "  2. 调度系统 (每日自动更新)"
echo ""
read -p "请选择 [1/2]: " choice

if [ "$choice" = "2" ]; then
    echo "启动调度系统..."
    python backend/scheduler.py
else
    echo "启动 API 服务..."
    echo "访问 http://localhost:5000 查看日报"
    echo ""
    python backend/api.py
fi
