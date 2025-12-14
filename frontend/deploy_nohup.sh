#!/bin/bash

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================"
echo "GEO Studio 前端 Nohup 部署脚本"
echo "========================================"

# 1. 停止旧服务
echo "[1/4] 正在停止旧服务..."
# 查找运行 vue-cli-service serve 的进程ID
PID=$(ps -ef | grep "vue-cli-service serve" | grep -v grep | awk '{print $2}')

if [ -n "$PID" ]; then
    echo "找到旧进程 PID: $PID，正在停止..."
    kill -9 $PID
    echo "旧服务已停止"
else
    echo "未发现运行中的前端服务"
fi

# 2. 安装依赖 (可选，如果确定依赖没变可以注释掉以加快速度)
echo "[2/4] 检查依赖..."
if [ ! -d "node_modules" ]; then
    echo "安装 node_modules..."
    npm install
else
    echo "node_modules 已存在，跳过安装 (如需更新请手动运行 npm install)"
fi

# 3. 启动服务
echo "[3/4] 启动新服务..."
# 使用 nohup 后台启动，日志输出到 frontend.log
# 注意：添加 -- --host 0.0.0.0 以允许外部访问
nohup npm run serve -- --host 0.0.0.0 > frontend.log 2>&1 &

NEW_PID=$!
echo "✅ 服务已启动! PID: $NEW_PID"
echo "日志文件: $SCRIPT_DIR/frontend.log"
echo "正在查看最后 10 行日志 (按 Ctrl+C 退出日志查看，服务不会停止):"
echo "注意：首次启动可能需要编译一段时间..."
echo "----------------------------------------"
sleep 2
tail -f frontend.log

