#!/bin/bash
# 前端启动脚本

# 脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================"
echo "GEO Studio 前端启动脚本"
echo "========================================"

# 检查Node.js版本
node_version=$(node --version 2>&1)
if [ $? -ne 0 ]; then
    echo "错误: 未检测到Node.js，请先安装Node.js"
    echo "推荐版本: Node.js 16+"
    exit 1
fi
echo "Node.js版本: $node_version"

# 检查npm
npm_version=$(npm --version 2>&1)
echo "npm版本: $npm_version"

# 安装依赖
if [ ! -d "node_modules" ]; then
    echo "安装依赖包..."
    npm install
    echo "依赖安装完成"
else
    echo "依赖已安装，跳过..."
fi

echo "========================================"
echo "启动Vue开发服务器..."
echo "前端地址: http://localhost:8080"
echo "API代理: http://localhost:5001"
echo "========================================"

# 启动开发服务器
npm run serve

