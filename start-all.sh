#!/bin/bash
# GEO Studio 一键启动脚本

echo "========================================"
echo "GEO Studio 启动脚本"
echo "========================================"

# 获取脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 检查环境
echo "检查环境..."

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未检测到Python 3"
    echo "请安装Python 3.8或更高版本"
    exit 1
fi
echo "✅ Python: $(python3 --version)"

# 检查Node.js
if ! command -v node &> /dev/null; then
    echo "❌ 错误: 未检测到Node.js"
    echo "请安装Node.js 16或更高版本"
    exit 1
fi
echo "✅ Node.js: $(node --version)"

# 检查MySQL
if ! command -v mysql &> /dev/null; then
    echo "⚠️  警告: 未检测到MySQL命令行工具"
    echo "请确保MySQL服务正在运行"
else
    echo "✅ MySQL: 已安装"
fi

echo ""
echo "========================================"
echo "1. 启动后端服务..."
echo "========================================"

# 启动后端
cd "$SCRIPT_DIR/backend"
./start.sh &
BACKEND_PID=$!
echo "后端服务PID: $BACKEND_PID"

# 等待后端启动
echo "等待后端服务启动（5秒）..."
sleep 5

# 检查后端是否启动成功
if curl -s http://localhost:5001/api/health > /dev/null; then
    echo "✅ 后端服务启动成功: http://localhost:5001"
else
    echo "⚠️  警告: 后端服务可能未正常启动"
    echo "请检查后端日志: backend/logs/app.log"
fi

echo ""
echo "========================================"
echo "2. 启动前端服务..."
echo "========================================"

# 启动前端
cd "$SCRIPT_DIR/frontend"
./start.sh &
FRONTEND_PID=$!
echo "前端服务PID: $FRONTEND_PID"

echo ""
echo "========================================"
echo "✅ 服务启动完成！"
echo "========================================"
echo ""
echo "访问地址:"
echo "  - 前端: http://localhost:8080"
echo "  - 后端API: http://localhost:5001/api"
echo ""
echo "停止服务:"
echo "  - 按 Ctrl+C 停止此脚本"
echo "  - 或运行: kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "日志文件:"
echo "  - 后端: backend/logs/app.log"
echo "  - 前端: 控制台输出"
echo ""
echo "========================================"

# 等待用户中断
wait

