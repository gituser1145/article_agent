#!/bin/bash

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================"
echo "GEO Studio 后端 Nohup 部署脚本"
echo "========================================"

# 1. 停止旧服务
echo "[1/4] 正在停止旧服务..."
# 查找运行 app.py 的进程ID
PID=$(ps -ef | grep "python app.py" | grep -v grep | awk '{print $2}')

if [ -n "$PID" ]; then
    echo "找到旧进程 PID: $PID，正在停止..."
    kill -9 $PID
    echo "旧服务已停止"
else
    echo "未发现运行中的后端服务"
fi

# 2. 检查并激活虚拟环境
echo "[2/4] 检查环境..."
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

echo "激活虚拟环境..."
source venv/bin/activate

# 3. 安装依赖
echo "[3/4] 安装依赖..."
pip install -r requirements.txt

# 4. 启动服务
echo "[4/4] 启动新服务..."
# app.py 中已配置 host='0.0.0.0'，无需在此处额外指定
# 使用 nohup 后台启动，日志输出到 backend.log
# -u 参数表示禁用 stdout 缓冲，让日志实时输出
nohup python -u app.py > backend.log 2>&1 &

NEW_PID=$!
echo "✅ 服务已启动! PID: $NEW_PID"
echo "日志文件: $SCRIPT_DIR/backend.log"
echo "正在查看最后 10 行日志 (按 Ctrl+C 退出日志查看，服务不会停止):"
echo "----------------------------------------"
sleep 2
tail -f backend.log

