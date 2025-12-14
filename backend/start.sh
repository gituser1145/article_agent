#!/bin/bash
# 后端启动脚本

# 脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================"
echo "GEO Studio 后端启动脚本"
echo "========================================"

# 检查Python版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python版本: $python_version"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "创建Python虚拟环境..."
    python3 -m venv venv
    echo "虚拟环境创建完成"
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 升级pip
echo "升级pip..."
pip install --upgrade pip

# 安装依赖
if [ ! -f "venv/.installed" ]; then
    echo "安装依赖包..."
    pip install -r requirements.txt
    touch venv/.installed
    echo "依赖安装完成"
else
    echo "依赖已安装，跳过..."
fi

# 创建必要的目录
mkdir -p logs
mkdir -p static/temp
mkdir -p static/uploads

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "警告: .env文件不存在！"
    if [ -f "env.example" ]; then
        echo "从env.example创建.env文件..."
        cp env.example .env
        echo "✅ .env文件已创建"
        echo "注意: 请检查并修改.env中的配置（特别是数据库密码和API密钥）"
        echo ""
    else
        echo "错误: env.example文件不存在"
        exit 1
    fi
fi

# 设置环境变量
export FLASK_APP=app.py
export FLASK_ENV=development

echo "========================================"
echo "启动Flask应用..."
echo "API地址: http://0.0.0.0:5001"
echo "========================================"

# 启动应用
python app.py

